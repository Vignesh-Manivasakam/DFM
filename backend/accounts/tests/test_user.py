import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import FieldDoesNotExist
from django.db import IntegrityError, transaction

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Test suite covering US-001 User model and manager acceptance criteria."""

    def test_tc_001_02_create_user(self):
        """
        TC-001-02: User creation stores email with lower-cased domain (normalize_email),
        hashes password, and does not have a username field.
        """
        user = User.objects.create_user(email="User@EXAMPLE.COM", password="testpassword123")
        assert user.email == "User@example.com"
        assert user.check_password("testpassword123") is True
        assert not hasattr(user, "username")

        # username field does not exist on model
        with pytest.raises(FieldDoesNotExist):
            User._meta.get_field("username")
        assert "username" not in [f.name for f in User._meta.fields]

    def test_tc_001_03_duplicate_email_raises_integrity_error(self):
        """TC-001-03: Creating two users with the same email raises IntegrityError."""
        User.objects.create_user(email="unique@example.com", password="password123")
        with pytest.raises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(email="unique@example.com", password="differentpassword")

    def test_tc_001_04_create_superuser(self):
        """TC-001-04: Superuser creation sets is_staff=True and is_superuser=True."""
        admin = User.objects.create_superuser(
            email="admin@example.com", password="adminpassword123"
        )
        assert admin.email == "admin@example.com"
        assert admin.is_staff is True
        assert admin.is_superuser is True
        assert admin.is_active is True
        assert admin.check_password("adminpassword123") is True

    def test_tc_001_05_create_user_empty_email_raises_value_error(self):
        """TC-001-05: Creating user with empty email or None raises ValueError."""
        with pytest.raises(ValueError):
            User.objects.create_user(email="", password="password123")

        with pytest.raises(ValueError):
            User.objects.create_user(email=None, password="password123")

    def test_tc_001_06_new_user_defaults(self):
        """
        TC-001-06: New user defaults match data model specification:
        language="en", email_on_new_review is True, onboarding_completed is False,
        sso_linked is False, avatar="".
        """
        user = User.objects.create_user(email="defaults@example.com", password="password123")
        assert user.language == "en"
        assert user.email_on_new_review is True
        assert user.onboarding_completed is False
        assert user.sso_linked is False
        assert user.avatar == ""

    def test_create_superuser_invalid_flags_raises_error(self):
        """create_superuser raises ValueError if is_staff or is_superuser is False."""
        with pytest.raises(ValueError, match="Superuser must have is_staff=True"):
            User.objects.create_superuser(
                email="fail_staff@example.com",
                password="pass",
                is_staff=False,
            )

        with pytest.raises(ValueError, match="Superuser must have is_superuser=True"):
            User.objects.create_superuser(
                email="fail_super@example.com",
                password="pass",
                is_superuser=False,
            )

    def test_ac_05_rest_framework_defaults(self):
        """AC-5: REST_FRAMEWORK defaults are SessionAuthentication + IsAuthenticated."""
        drf_settings = getattr(settings, "REST_FRAMEWORK", {})
        assert drf_settings.get("DEFAULT_AUTHENTICATION_CLASSES") == [
            "rest_framework.authentication.SessionAuthentication",
        ]
        assert drf_settings.get("DEFAULT_PERMISSION_CLASSES") == [
            "rest_framework.permissions.IsAuthenticated",
        ]
