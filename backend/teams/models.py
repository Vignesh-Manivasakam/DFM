import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class TeamRole(models.TextChoices):
    """Workspace membership roles."""

    ADMIN = "admin", "Admin"
    MEMBER = "member", "Member"
    BILLING_ADMIN = "billing_admin", "Billing Admin"


class DriveKind(models.TextChoices):
    """Supported workspace drive kinds."""

    TEAM = "team", "Team"
    PERSONAL = "personal", "Personal"


class Team(models.Model):
    """Workspace team owning shared drives, memberships, and team-scoped resources."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "teams_team"

    def __str__(self) -> str:
        return self.name


class Membership(models.Model):
    """Associates a user with a team and a workspace role."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=TeamRole.choices,
        default=TeamRole.MEMBER,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "teams_membership"
        constraints = [
            models.UniqueConstraint(
                fields=["team", "user"],
                name="unique_team_membership",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "created_at"],
                name="idx_membership_user_created",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user} @ {self.team} ({self.role})"


class Drive(models.Model):
    """Workspace file container: one shared team drive and one personal drive per user."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name="drives")
    kind = models.CharField(max_length=20, choices=DriveKind.choices)
    name = models.CharField(max_length=100)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="personal_drives",
    )

    class Meta:
        db_table = "teams_drive"
        constraints = [
            models.UniqueConstraint(
                fields=["team"],
                condition=Q(kind=DriveKind.TEAM),
                name="unique_team_drive_per_team",
            ),
            models.UniqueConstraint(
                fields=["team", "owner"],
                condition=Q(kind=DriveKind.PERSONAL),
                name="unique_personal_drive_per_team_owner",
            ),
            models.CheckConstraint(
                condition=(
                    Q(kind=DriveKind.TEAM, owner__isnull=True)
                    | Q(kind=DriveKind.PERSONAL, owner__isnull=False)
                ),
                name="check_drive_owner_matches_kind",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.kind})"
