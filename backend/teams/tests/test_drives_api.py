"""
Tests for US-020: GET /api/drives/ and populated team/role on /api/auth/me/.

Test cases:
- TC-020-04: Login then GET /api/drives/ returns 2 items (team + personal) with accurate
  role, member_count, external, and externals.
- TC-020-05: GET /api/auth/me/ after login populates team {id, name, plan} and role.
"""

import pytest
from rest_framework import status

from teams.models import Membership, TeamRole
from teams.services import ensure_default_team, ensure_user_workspace

EXPECTED_DRIVE_KEYS = {
    "id",
    "kind",
    "name",
    "role",
    "member_count",
    "external",
    "externals",
}


@pytest.mark.django_db
def test_drives_requires_authentication(api_client):
    """GET /api/drives/ rejects unauthenticated requests."""
    response = api_client.get("/api/drives/")
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_tc_020_04_login_then_get_drives_member_and_admin_roles(api_client, user_factory):
    """
    TC-020-04: Login then GET /api/drives/ returns 2 items (team + personal 'My drive')
    with accurate role, member_count, external=False, externals=[].
    """
    admin_password = "AdminPassword123!"
    member_password = "MemberPassword123!"
    admin = user_factory(email="drives-admin@example.com", password=admin_password)
    member = user_factory(email="drives-member@example.com", password=member_password)

    team = ensure_default_team(admin_user=admin)
    ensure_user_workspace(admin)

    # Admin logs in and fetches drives
    login_admin = api_client.post(
        "/api/auth/login/",
        {"email": admin.email, "password": admin_password},
        format="json",
    )
    assert login_admin.status_code == status.HTTP_200_OK

    admin_drives_resp = api_client.get("/api/drives/")
    assert admin_drives_resp.status_code == status.HTTP_200_OK
    admin_drives = admin_drives_resp.json()
    assert isinstance(admin_drives, list)
    assert len(admin_drives) == 2

    by_kind_admin = {item["kind"]: item for item in admin_drives}
    assert set(by_kind_admin.keys()) == {"team", "personal"}
    for item in admin_drives:
        assert set(item.keys()) == EXPECTED_DRIVE_KEYS
        assert item["external"] is False
        assert item["externals"] == []

    assert by_kind_admin["team"]["name"] == team.name
    assert by_kind_admin["team"]["role"] == "owner"
    assert by_kind_admin["team"]["member_count"] == 1

    assert by_kind_admin["personal"]["name"] == "My drive"
    assert by_kind_admin["personal"]["role"] == "owner"
    assert by_kind_admin["personal"]["member_count"] == 0

    # Member logs in on fresh client and fetches drives
    api_client.post("/api/auth/logout/")
    login_member = api_client.post(
        "/api/auth/login/",
        {"email": member.email, "password": member_password},
        format="json",
    )
    assert login_member.status_code == status.HTTP_200_OK

    member_drives_resp = api_client.get("/api/drives/")
    assert member_drives_resp.status_code == status.HTTP_200_OK
    member_drives = member_drives_resp.json()
    assert len(member_drives) == 2

    by_kind_member = {item["kind"]: item for item in member_drives}
    assert by_kind_member["team"]["name"] == team.name
    assert by_kind_member["team"]["role"] == "editor"
    assert by_kind_member["team"]["member_count"] == 2

    # Member sees their own personal drive, not admin's
    assert by_kind_member["personal"]["id"] != by_kind_admin["personal"]["id"]
    assert by_kind_member["personal"]["name"] == "My drive"
    assert by_kind_member["personal"]["role"] == "owner"
    assert by_kind_member["personal"]["member_count"] == 0


@pytest.mark.django_db
def test_drives_visible_to_billing_admin(api_client, user_factory):
    """A billing_admin still sees both drives (team drive role='editor', personal='owner')."""
    admin = user_factory(email="bill-admin-seed@example.com")
    billing_user = user_factory(email="billing@example.com")
    team = ensure_default_team(admin_user=admin)
    Membership.objects.create(team=team, user=billing_user, role=TeamRole.BILLING_ADMIN)
    ensure_user_workspace(billing_user)

    api_client.force_authenticate(user=billing_user)
    response = api_client.get("/api/drives/")
    assert response.status_code == status.HTTP_200_OK
    drives = {item["kind"]: item for item in response.json()}
    assert set(drives.keys()) == {"team", "personal"}
    assert drives["team"]["role"] == "editor"
    assert drives["personal"]["role"] == "owner"


@pytest.mark.django_db
def test_tc_020_05_me_after_login_populates_team_and_role(api_client, user_factory):
    """
    TC-020-05: GET /api/auth/me/ after login returns populated team {id, name, plan}
    and role.
    """
    admin = user_factory(email="me-admin@example.com")
    team = ensure_default_team(admin_user=admin)

    password = "MeTestPassword123!"
    user = user_factory(email="me-member@example.com", password=password)

    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": user.email, "password": password},
        format="json",
    )
    assert login_resp.status_code == status.HTTP_200_OK
    login_data = login_resp.json()
    assert login_data["team"] == {
        "id": str(team.id),
        "name": team.name,
        "plan": "internal",
    }
    assert login_data["role"] == TeamRole.MEMBER

    me_resp = api_client.get("/api/auth/me/")
    assert me_resp.status_code == status.HTTP_200_OK
    me_data = me_resp.json()
    assert me_data["team"] == {
        "id": str(team.id),
        "name": team.name,
        "plan": "internal",
    }
    assert me_data["role"] == TeamRole.MEMBER
