"""
Tests for US-010: Session login, logout, CSRF, and current user API.

Test cases:
- TC-010-01: Login with correct credentials -> 200, exact payload keys, sessionid cookie.
- TC-010-02: Wrong password and unknown email -> 400 with identical generic body, no session.
- TC-010-03: Case-insensitive email login (USER@EXAMPLE.COM) -> 200.
- TC-010-04: Inactive user cannot log in -> 400 with identical generic body, no session.
- TC-010-05: GET /api/auth/me/ without session -> 403.
- TC-010-06: POST /api/auth/logout/ -> 204, then GET /api/auth/me/ -> 403.
- TC-010-07: CSRF enforced on login and logout (enforce_csrf_checks=True without token -> 403).
- TC-010-08: 11th failed login for one email within 15 minutes -> 429.
- TC-010-09: Unit test on MeSerializer -> no password, no phone, no excluded fields.
"""

import logging
from uuid import UUID

import pytest
from django.conf import settings
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APIClient

EXPECTED_ME_KEYS = {
    "id",
    "email",
    "first_name",
    "last_name",
    "language",
    "role",
    "team",
    "email_on_new_review",
    "avatar",
    "onboarding_completed",
    "has_usable_password",
    "sso_linked",
    "is_superuser",
}

EXCLUDED_ME_KEYS = {
    "password",
    "phone",
    "marketing_opt_in",
    "is_impersonating",
    "organization",
    "google_linked",
}

GENERIC_LOGIN_ERROR = {"detail": "Invalid email or password."}


@pytest.fixture(autouse=True)
def _clear_cache():
    """Ensure login throttle cache state is isolated between tests."""
    cache.clear()
    yield
    cache.clear()


@pytest.mark.django_db
def test_csrf_endpoint_sets_cookie_without_auth(api_client):
    """GET /api/auth/csrf/ is public, returns 204, and sets csrftoken cookie."""
    response = api_client.get("/api/auth/csrf/")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert "csrftoken" in response.cookies
    assert response.cookies["csrftoken"].value


@pytest.mark.django_db
def test_tc_010_01_login_success_returns_me_payload_and_httponly_samesite_cookie(
    api_client, user_factory
):
    """
    TC-010-01: Login with correct credentials returns 200, exact MeSerializer payload keys,
    and sets an HttpOnly, SameSite sessionid cookie.
    """
    password = "CorrectPassword123!"
    user = user_factory(
        email="engineer@example.com",
        password=password,
        first_name="Ada",
        last_name="Lovelace",
        onboarding_completed=True,
    )

    response = api_client.post(
        "/api/auth/login/",
        {"email": "engineer@example.com", "password": password},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert set(data.keys()) == EXPECTED_ME_KEYS
    assert data["id"] == user.id
    assert data["email"] == "engineer@example.com"
    assert data["first_name"] == "Ada"
    assert data["last_name"] == "Lovelace"
    assert data["language"] == "en"
    assert data["role"] == "member"
    assert set(data["team"].keys()) == {"id", "name", "plan"}
    assert UUID(data["team"]["id"])
    assert data["team"]["name"] == settings.DEFAULT_TEAM_NAME
    assert data["team"]["plan"] == "internal"
    assert data["email_on_new_review"] is True
    assert data["avatar"] == ""
    assert data["onboarding_completed"] is True
    assert data["has_usable_password"] is True
    assert data["sso_linked"] is False
    assert data["is_superuser"] is False

    # Session cookie attributes: HttpOnly and SameSite
    assert "sessionid" in response.cookies
    session_cookie = response.cookies["sessionid"]
    assert session_cookie.value
    assert session_cookie["httponly"] is True
    assert str(session_cookie["samesite"]).lower() in {"lax", "strict"}

    # Authenticated session persists to /api/auth/me/
    me_response = api_client.get("/api/auth/me/")
    assert me_response.status_code == status.HTTP_200_OK
    assert me_response.json() == data


@pytest.mark.django_db
def test_tc_010_02_wrong_password_and_unknown_email_return_identical_generic_error(
    api_client, user_factory
):
    """
    TC-010-02: Wrong password and unknown email both return 400 with identical generic body
    and set no sessionid cookie.
    """
    user_factory(email="known@example.com", password="CorrectPassword123!")

    wrong_pw_resp = api_client.post(
        "/api/auth/login/",
        {"email": "known@example.com", "password": "WrongPassword999!"},
        format="json",
    )
    unknown_email_resp = api_client.post(
        "/api/auth/login/",
        {"email": "unknown@example.com", "password": "WrongPassword999!"},
        format="json",
    )

    assert wrong_pw_resp.status_code == status.HTTP_400_BAD_REQUEST
    assert unknown_email_resp.status_code == status.HTTP_400_BAD_REQUEST
    assert wrong_pw_resp.json() == GENERIC_LOGIN_ERROR
    assert unknown_email_resp.json() == GENERIC_LOGIN_ERROR
    assert wrong_pw_resp.json() == unknown_email_resp.json()
    assert "sessionid" not in wrong_pw_resp.cookies
    assert "sessionid" not in unknown_email_resp.cookies


@pytest.mark.django_db
def test_tc_010_03_login_case_insensitive_email(api_client, user_factory):
    """TC-010-03: Login as USER@EXAMPLE.COM succeeds for user@example.com."""
    password = "CaseTestPassword123!"
    user_factory(email="user@example.com", password=password)

    response = api_client.post(
        "/api/auth/login/",
        {"email": "USER@EXAMPLE.COM", "password": password},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["email"] == "user@example.com"
    assert "sessionid" in response.cookies


@pytest.mark.django_db
def test_tc_010_04_inactive_user_cannot_login(api_client, user_factory):
    """
    TC-010-04: Inactive user cannot log in; returns 400 with the same generic error
    and no session cookie.
    """
    password = "InactivePassword123!"
    user_factory(email="inactive@example.com", password=password, is_active=False)

    response = api_client.post(
        "/api/auth/login/",
        {"email": "inactive@example.com", "password": password},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == GENERIC_LOGIN_ERROR
    assert "sessionid" not in response.cookies


@pytest.mark.django_db
def test_tc_010_05_me_without_session_returns_403(api_client):
    """TC-010-05: GET /api/auth/me/ without a session returns 403."""
    response = api_client.get("/api/auth/me/")
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_tc_010_06_logout_flushes_session_and_me_returns_403(api_client, user_factory):
    """TC-010-06: POST /api/auth/logout/ returns 204 and /api/auth/me/ returns 403 afterwards."""
    password = "LogoutPassword123!"
    user_factory(email="logout@example.com", password=password)

    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": "logout@example.com", "password": password},
        format="json",
    )
    assert login_resp.status_code == status.HTTP_200_OK
    assert api_client.get("/api/auth/me/").status_code == status.HTTP_200_OK

    logout_resp = api_client.post("/api/auth/logout/")
    assert logout_resp.status_code == status.HTTP_204_NO_CONTENT

    me_after = api_client.get("/api/auth/me/")
    assert me_after.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_tc_010_07_csrf_enforced_on_login_and_logout(user_factory):
    """
    TC-010-07: With APIClient(enforce_csrf_checks=True), login and logout without CSRF token
    return 403, and both succeed when X-CSRFToken matches the csrftoken cookie.
    """
    password = "CsrfPassword123!"
    user_factory(email="csrf@example.com", password=password)
    client = APIClient(enforce_csrf_checks=True)

    # 1. Login without CSRF token -> 403
    login_no_csrf = client.post(
        "/api/auth/login/",
        {"email": "csrf@example.com", "password": password},
        format="json",
    )
    assert login_no_csrf.status_code == status.HTTP_403_FORBIDDEN

    # 2. Fetch CSRF cookie, then login with X-CSRFToken -> 200
    csrf_resp = client.get("/api/auth/csrf/")
    assert csrf_resp.status_code == status.HTTP_204_NO_CONTENT
    csrf_token = client.cookies["csrftoken"].value

    login_with_csrf = client.post(
        "/api/auth/login/",
        {"email": "csrf@example.com", "password": password},
        format="json",
        HTTP_X_CSRFTOKEN=csrf_token,
    )
    assert login_with_csrf.status_code == status.HTTP_200_OK

    # 3. Logout without CSRF token -> 403
    logout_no_csrf = client.post("/api/auth/logout/")
    assert logout_no_csrf.status_code == status.HTTP_403_FORBIDDEN

    # 4. Logout with rotated CSRF token -> 204
    rotated_csrf_token = client.cookies["csrftoken"].value
    logout_with_csrf = client.post(
        "/api/auth/logout/",
        HTTP_X_CSRFTOKEN=rotated_csrf_token,
    )
    assert logout_with_csrf.status_code == status.HTTP_204_NO_CONTENT
    assert client.get("/api/auth/me/").status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_tc_010_08_failed_login_throttle_11th_returns_429(api_client, user_factory):
    """TC-010-08: 10 failed logins return 400; the 11th failed login within 15 min returns 429."""
    user_factory(email="throttle@example.com", password="RealPassword123!")

    for attempt in range(10):
        email = "THROTTLE@example.com" if attempt % 2 else "throttle@example.com"
        resp = api_client.post(
            "/api/auth/login/",
            {"email": email, "password": "WrongPassword!"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST, (
            f"Expected 400 on attempt {attempt + 1}, got {resp.status_code}"
        )

    eleventh = api_client.post(
        "/api/auth/login/",
        {"email": "throttle@example.com", "password": "WrongPassword!"},
        format="json",
    )
    assert eleventh.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    # Throttle is scoped per email, so another account can still attempt login
    user_factory(email="other@example.com", password="RealPassword123!")
    other_resp = api_client.post(
        "/api/auth/login/",
        {"email": "other@example.com", "password": "RealPassword123!"},
        format="json",
    )
    assert other_resp.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_tc_010_09_me_serializer_excludes_password_and_phone(user_factory):
    """TC-010-09: MeSerializer payload matches exact expected keys and excludes password/phone."""
    from accounts.serializers import MeSerializer

    user = user_factory(email="unit@example.com", password="UnitSecretPassword123!")
    payload = MeSerializer(user).data

    assert set(payload.keys()) == EXPECTED_ME_KEYS
    for forbidden in EXCLUDED_ME_KEYS:
        assert forbidden not in payload
    assert payload["team"] is None
    assert payload["role"] is None
    assert payload["has_usable_password"] is True


@pytest.mark.django_db
def test_no_password_or_hash_in_responses_or_logs(api_client, user_factory, caplog):
    """Auth responses and log output must never contain plaintext passwords or password hashes."""
    password = "SuperSecretLogCheckPassword987!"
    user = user_factory(email="logcheck@example.com", password=password)
    password_hash = user.password

    with caplog.at_level(logging.DEBUG):
        fail_resp = api_client.post(
            "/api/auth/login/",
            {"email": "logcheck@example.com", "password": "WrongLogPassword111!"},
            format="json",
        )
        ok_resp = api_client.post(
            "/api/auth/login/",
            {"email": "logcheck@example.com", "password": password},
            format="json",
        )
        me_resp = api_client.get("/api/auth/me/")
        logout_resp = api_client.post("/api/auth/logout/")

    for resp in (fail_resp, ok_resp, me_resp, logout_resp):
        body = resp.content.decode("utf-8", errors="ignore")
        assert password not in body
        assert "WrongLogPassword111!" not in body
        assert password_hash not in body

    assert password not in caplog.text
    assert "WrongLogPassword111!" not in caplog.text
    assert password_hash not in caplog.text


@pytest.mark.django_db
def test_session_fixation_rotates_session_key_on_login(api_client, user_factory):
    """Login via Django's login() cycles an existing anonymous session key (session fixation)."""
    password = "FixationPassword123!"
    user_factory(email="fixation@example.com", password=password)

    csrf_resp = api_client.get("/api/auth/csrf/")
    assert csrf_resp.status_code == status.HTTP_204_NO_CONTENT

    session = api_client.session
    session["pre_login"] = "anon"
    session.save()
    old_session_key = api_client.cookies["sessionid"].value
    assert old_session_key

    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": "fixation@example.com", "password": password},
        format="json",
    )
    assert login_resp.status_code == status.HTTP_200_OK
    assert "sessionid" in login_resp.cookies
    new_session_key = login_resp.cookies["sessionid"].value
    assert new_session_key
    assert new_session_key != old_session_key


@pytest.mark.django_db
def test_session_replay_after_logout_returns_403(api_client, user_factory):
    """Replaying a saved sessionid cookie on a fresh client after logout returns 403."""
    password = "ReplayPassword123!"
    user_factory(email="replay@example.com", password=password)

    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": "replay@example.com", "password": password},
        format="json",
    )
    assert login_resp.status_code == status.HTTP_200_OK
    saved_session_id = login_resp.cookies["sessionid"].value
    assert saved_session_id

    logout_resp = api_client.post("/api/auth/logout/")
    assert logout_resp.status_code == status.HTTP_204_NO_CONTENT

    fresh_client = APIClient()
    fresh_client.cookies["sessionid"] = saved_session_id
    replay_resp = fresh_client.get("/api/auth/me/")
    assert replay_resp.status_code == status.HTTP_403_FORBIDDEN
