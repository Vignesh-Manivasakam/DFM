"""
Tests for US-020: Default team, memberships, and drives setup (per decision D-40).

Test cases:
- TC-020-01: ensure_user_workspace(user1) + ensure_user_workspace(user2) after
  ensure_default_team(admin) -> 1 team total, both role="member", 2 personal drives.
- TC-020-02: Calling ensure_default_team and ensure_user_workspace twice is idempotent.
- TC-020-03 (D-40): Only seeded admin is admin; ordinary users joining via
  ensure_user_workspace receive role="member" even if no admin exists yet.
- TC-020-06: Creating a second Membership for same (team, user) raises IntegrityError.
"""

from io import StringIO

import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APIClient

from teams.models import Drive, DriveKind, Membership, Team, TeamRole
from teams.services import (
    ensure_default_team,
    ensure_user_workspace,
    get_active_team,
)


@pytest.mark.django_db
def test_tc_020_01_two_users_join_same_default_team_as_members(user_factory):
    """
    TC-020-01 (unit): After ensure_default_team(admin), calling ensure_user_workspace
    for two users joins both to the same default team with role='member' and creates
    a personal drive for each.
    """
    admin = user_factory(email="admin-seed@example.com")
    user1 = user_factory(email="user1@example.com")
    user2 = user_factory(email="user2@example.com")

    team = ensure_default_team(admin_user=admin)
    m1 = ensure_user_workspace(user1)
    m2 = ensure_user_workspace(user2)

    assert Team.objects.count() == 1
    assert Membership.objects.count() == 3
    assert m1.team_id == team.id
    assert m2.team_id == team.id
    assert m1.role == TeamRole.MEMBER
    assert m2.role == TeamRole.MEMBER

    assert Drive.objects.filter(team=team, kind=DriveKind.TEAM).count() == 1
    personal_drives = Drive.objects.filter(team=team, kind=DriveKind.PERSONAL)
    assert personal_drives.count() == 2
    assert personal_drives.filter(owner=user1, name="My drive").exists()
    assert personal_drives.filter(owner=user2, name="My drive").exists()


@pytest.mark.django_db
def test_tc_020_01_two_users_logging_in_end_up_in_same_team(user_factory):
    """
    TC-020-01 (login flow): Given a seeded default team with an admin, when two new
    users log in, both join the same default team with role='member' and get personal drives.
    """
    admin = user_factory(email="admin-login@example.com")
    ensure_default_team(admin_user=admin)

    password = "UserLoginPassword123!"
    user1 = user_factory(email="login1@example.com", password=password)
    user2 = user_factory(email="login2@example.com", password=password)

    client1 = APIClient()
    client2 = APIClient()

    resp1 = client1.post(
        "/api/auth/login/",
        {"email": user1.email, "password": password},
        format="json",
    )
    resp2 = client2.post(
        "/api/auth/login/",
        {"email": user2.email, "password": password},
        format="json",
    )

    assert resp1.status_code == status.HTTP_200_OK
    assert resp2.status_code == status.HTTP_200_OK
    assert Team.objects.count() == 1
    assert resp1.json()["team"]["id"] == resp2.json()["team"]["id"]
    assert resp1.json()["role"] == TeamRole.MEMBER
    assert resp2.json()["role"] == TeamRole.MEMBER
    assert Drive.objects.filter(kind=DriveKind.PERSONAL, owner=user1).count() == 1
    assert Drive.objects.filter(kind=DriveKind.PERSONAL, owner=user2).count() == 1


@pytest.mark.django_db
def test_tc_020_02_ensure_default_team_and_workspace_idempotent(user_factory):
    """
    TC-020-02: Calling ensure_default_team() repeatedly and ensure_user_workspace()
    twice per user leaves exactly 1 team, 1 team drive, and 1 personal drive per user.
    """
    admin = user_factory(email="admin-idem@example.com")
    user1 = user_factory(email="member1-idem@example.com")
    user2 = user_factory(email="member2-idem@example.com")

    team1 = ensure_default_team(admin_user=admin)
    team2 = ensure_default_team(admin_user=admin)
    team3 = ensure_default_team()
    assert team1.id == team2.id == team3.id
    assert Team.objects.count() == 1
    assert Drive.objects.filter(kind=DriveKind.TEAM).count() == 1
    assert Membership.objects.count() == 1

    m1_first = ensure_user_workspace(user1)
    m2_first = ensure_user_workspace(user2)
    counts_after_first = (
        Team.objects.count(),
        Membership.objects.count(),
        Drive.objects.filter(kind=DriveKind.TEAM).count(),
        Drive.objects.filter(kind=DriveKind.PERSONAL).count(),
    )

    m1_second = ensure_user_workspace(user1)
    m2_second = ensure_user_workspace(user2)
    counts_after_second = (
        Team.objects.count(),
        Membership.objects.count(),
        Drive.objects.filter(kind=DriveKind.TEAM).count(),
        Drive.objects.filter(kind=DriveKind.PERSONAL).count(),
    )

    assert m1_first.id == m1_second.id
    assert m2_first.id == m2_second.id
    assert counts_after_first == (1, 3, 1, 2)
    assert counts_after_second == counts_after_first
    assert Drive.objects.filter(kind=DriveKind.PERSONAL, owner=user1).count() == 1
    assert Drive.objects.filter(kind=DriveKind.PERSONAL, owner=user2).count() == 1


@pytest.mark.django_db
def test_tc_020_03_ordinary_user_always_joins_as_member_per_d40(user_factory):
    """
    TC-020-03 (per D-40): Even if no admin exists on the default team yet, an ordinary
    user joining via ensure_user_workspace() receives role='member' (only the seeded
    admin via ensure_default_team(admin_user=...) / seed_dev receives role='admin').
    """
    user1 = user_factory(email="first-user@example.com")
    user2 = user_factory(email="second-user@example.com")

    ensure_default_team()
    assert not Membership.objects.filter(role=TeamRole.ADMIN).exists()

    m1 = ensure_user_workspace(user1)
    m2 = ensure_user_workspace(user2)

    assert m1.role == TeamRole.MEMBER
    assert m2.role == TeamRole.MEMBER
    assert m2.team_id == m1.team_id
    assert Drive.objects.filter(team=m1.team, kind=DriveKind.PERSONAL, owner=user1).count() == 1
    assert Drive.objects.filter(team=m2.team, kind=DriveKind.PERSONAL, owner=user2).count() == 1


@pytest.mark.django_db
def test_tc_020_06_duplicate_membership_rejected_by_db(user_factory):
    """
    TC-020-06: Creating a second Membership for the same (team, user) raises IntegrityError.
    """
    user = user_factory(email="dup-member@example.com")
    team = ensure_default_team()
    Membership.objects.create(team=team, user=user, role=TeamRole.MEMBER)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Membership.objects.create(team=team, user=user, role=TeamRole.ADMIN)


@pytest.mark.django_db
def test_drive_uniqueness_constraints_enforced_by_db(user_factory):
    """
    Database enforces at most one team drive per team and one personal drive per (team, owner).
    """
    user = user_factory(email="drive-owner@example.com")
    team = ensure_default_team()

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Drive.objects.create(team=team, kind=DriveKind.TEAM, name="Duplicate Team Drive")

    Drive.objects.create(team=team, kind=DriveKind.PERSONAL, name="My drive", owner=user)
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Drive.objects.create(team=team, kind=DriveKind.PERSONAL, name="My drive 2", owner=user)


@pytest.mark.django_db
def test_duplicate_team_name_rejected_by_db():
    """Database enforces uniqueness on Team.name."""
    Team.objects.create(name="Engineering")
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Team.objects.create(name="Engineering")


@pytest.mark.django_db
def test_deleting_user_with_personal_drive_raises_protected_error(user_factory):
    """Deleting a user who owns a personal drive raises ProtectedError."""
    user = user_factory(email="protected-owner@example.com")
    ensure_user_workspace(user)

    with pytest.raises(ProtectedError):
        user.delete()


@pytest.mark.django_db
def test_deleting_team_with_drive_raises_protected_error():
    """Deleting a team that owns a drive raises ProtectedError (Drive.team uses PROTECT)."""
    team = ensure_default_team()

    with pytest.raises(ProtectedError):
        team.delete()


@pytest.mark.django_db
def test_default_team_name_uses_setting():
    """Seeded default team name comes from settings.DEFAULT_TEAM_NAME, not a hard-coded string."""
    with override_settings(DEFAULT_TEAM_NAME="Propulsion Systems"):
        team = ensure_default_team()

    assert team.name == "Propulsion Systems"
    team_drive = Drive.objects.get(team=team, kind=DriveKind.TEAM)
    assert team_drive.name == "Propulsion Systems"


@pytest.mark.django_db
def test_get_active_team_returns_current_team_or_none(user_factory):
    """get_active_team(user) returns None before membership and the user's Team afterwards."""
    user = user_factory(email="active-team@example.com")
    assert get_active_team(user) is None

    membership = ensure_user_workspace(user)
    assert get_active_team(user) == membership.team


@pytest.mark.django_db
def test_seed_dev_seeds_default_team_admin_and_drives(monkeypatch, settings):
    """seed_dev creates default team, admin membership, and drives idempotently."""
    settings.DEBUG = True
    monkeypatch.setenv("DEV_SEED_PASSWORD", "SeedWorkspacePass123!")

    with override_settings(DEFAULT_TEAM_NAME="Aero Workspace"):
        call_command("seed_dev", stdout=StringIO())
        call_command("seed_dev", stdout=StringIO())

    assert Team.objects.count() == 1
    team = Team.objects.get()
    assert team.name == "Aero Workspace"
    assert Membership.objects.filter(team=team, role=TeamRole.ADMIN).count() == 1
    assert Drive.objects.filter(team=team, kind=DriveKind.TEAM, name="Aero Workspace").count() == 1
    assert Drive.objects.filter(team=team, kind=DriveKind.PERSONAL, name="My drive").count() == 1
