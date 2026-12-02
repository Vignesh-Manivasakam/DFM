from django.conf import settings
from django.db import transaction
from django.db.models import Case, IntegerField, Q, QuerySet, Value, When

from teams.models import Drive, DriveKind, Membership, Team, TeamRole


def get_active_membership(user) -> Membership | None:
    """Return the user's active team Membership, or None if unauthenticated or unassigned."""
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    return (
        Membership.objects.select_related("team").filter(user=user).order_by("created_at").first()
    )


def get_active_team(user) -> Team | None:
    """Return the user's current Team, or None if they have no membership."""
    membership = get_active_membership(user)
    return membership.team if membership is not None else None


@transaction.atomic
def ensure_default_team(admin_user=None) -> Team:
    """
    Idempotently fetch or create the single default Team named by
    settings.DEFAULT_TEAM_NAME and its shared team Drive. When admin_user
    is provided, ensure that user holds an admin Membership.
    """
    team_name = getattr(settings, "DEFAULT_TEAM_NAME", "Engineering")
    team, _ = Team.objects.get_or_create(name=team_name)
    Drive.objects.get_or_create(
        team=team,
        kind=DriveKind.TEAM,
        defaults={"name": team.name, "owner": None},
    )
    if admin_user is not None:
        membership, created = Membership.objects.get_or_create(
            team=team,
            user=admin_user,
            defaults={"role": TeamRole.ADMIN},
        )
        if not created and membership.role != TeamRole.ADMIN:
            membership.role = TeamRole.ADMIN
            membership.save(update_fields=["role"])
    return team


@transaction.atomic
def ensure_user_workspace(user, default_role: str = TeamRole.MEMBER) -> Membership:
    """
    Idempotently ensure the user belongs to the default team (joining with
    default_role per D-40 if they have no Membership yet) and has a personal
    Drive named 'My drive'.
    """
    membership = get_active_membership(user)
    if membership is None:
        team = ensure_default_team()
        membership, _ = Membership.objects.get_or_create(
            team=team,
            user=user,
            defaults={"role": default_role},
        )
    else:
        team = membership.team
        Drive.objects.get_or_create(
            team=team,
            kind=DriveKind.TEAM,
            defaults={"name": team.name, "owner": None},
        )

    Drive.objects.get_or_create(
        team=team,
        kind=DriveKind.PERSONAL,
        owner=user,
        defaults={"name": "My drive"},
    )
    return membership


def get_user_drives_context(user) -> tuple[QuerySet[Drive], Membership | None, int]:
    """
    Return the drives visible to user (team drive + user's own personal drive),
    together with their active membership and team member count.
    """
    membership = get_active_membership(user)
    if membership is None:
        return Drive.objects.none(), None, 0

    member_count = Membership.objects.filter(team=membership.team).count()
    drives = (
        Drive.objects.filter(team=membership.team)
        .filter(Q(kind=DriveKind.TEAM) | Q(kind=DriveKind.PERSONAL, owner=user))
        .annotate(
            _kind_order=Case(
                When(kind=DriveKind.TEAM, then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            )
        )
        .order_by("_kind_order", "name")
    )
    return drives, membership, member_count
