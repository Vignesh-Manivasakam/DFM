"""Tests for seed_dev management command (US-005)."""

from io import StringIO
from typing import Any

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

User = get_user_model()


@pytest.mark.django_db
class TestSeedDevCommand:
    """Test suite covering US-005 seed_dev management command."""

    @pytest.fixture(autouse=True)
    def _enable_debug(self, settings: Any) -> None:
        """Ensure DEBUG is enabled by default as Django test runner forces DEBUG=False."""
        settings.DEBUG = True

    def test_tc_005_01_seed_dev_idempotent_creates_and_updates_user(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """
        TC-005-01: call_command("seed_dev") twice with DEV_SEED_PASSWORD set.
        Asserts exactly one User exists, user attributes are populated,
        check_password returns True, and password is not leaked in command output.
        """
        test_password = "SecretDevPassword123!"
        monkeypatch.setenv("DEV_SEED_PASSWORD", test_password)

        # Initial call creates user
        out1 = StringIO()
        call_command("seed_dev", stdout=out1)
        output1 = out1.getvalue()

        assert "Created dev user 'test@example.com'" in output1
        assert test_password not in output1

        assert User.objects.filter(email="test@example.com").count() == 1
        user1 = User.objects.get(email="test@example.com")
        assert user1.first_name == "Test"
        assert user1.last_name == "User"
        assert user1.onboarding_completed is True
        assert user1.is_active is True
        assert user1.check_password(test_password) is True

        # Second call updates user idempotently without creating duplicates
        out2 = StringIO()
        call_command("seed_dev", stdout=out2)
        output2 = out2.getvalue()

        assert "Updated dev user 'test@example.com'" in output2
        assert test_password not in output2

        assert User.objects.filter(email="test@example.com").count() == 1
        user2 = User.objects.get(email="test@example.com")
        assert user2.id == user1.id
        assert user2.check_password(test_password) is True

    def test_tc_005_01_seed_dev_supports_setting_or_env(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Verify that DEV_SEED_PASSWORD works when provided via Django settings override."""
        monkeypatch.delenv("DEV_SEED_PASSWORD", raising=False)
        test_password = "SettingsConfiguredPassword456!"

        with override_settings(DEV_SEED_PASSWORD=test_password):
            call_command("seed_dev")

        user = User.objects.get(email="test@example.com")
        assert user.check_password(test_password) is True

    @pytest.mark.parametrize(
        "empty_val",
        ["", "   ", "\t\n"],
        ids=["empty-string", "spaces-only", "whitespace-only"],
    )
    def test_tc_005_02_seed_dev_missing_or_empty_password_raises(
        self, monkeypatch: pytest.MonkeyPatch, empty_val: str
    ) -> None:
        """
        TC-005-02: call_command("seed_dev") with DEV_SEED_PASSWORD unset or whitespace.
        Asserts CommandError is raised with message containing "DEV_SEED_PASSWORD is not set".
        """
        monkeypatch.setenv("DEV_SEED_PASSWORD", empty_val)

        with override_settings(DEV_SEED_PASSWORD=""):
            with pytest.raises(CommandError, match=r"DEV_SEED_PASSWORD is not set"):
                call_command("seed_dev")

        # Verify no user created
        assert not User.objects.filter(email="test@example.com").exists()

    def test_tc_005_02_seed_dev_unset_env_and_settings_raises(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """TC-005-02: call_command("seed_dev") with DEV_SEED_PASSWORD completely unset."""
        monkeypatch.delenv("DEV_SEED_PASSWORD", raising=False)

        with override_settings(DEV_SEED_PASSWORD=""):
            with pytest.raises(CommandError, match=r"DEV_SEED_PASSWORD is not set"):
                call_command("seed_dev")

        assert not User.objects.filter(email="test@example.com").exists()

    def test_tc_005_03_seed_dev_refuses_when_debug_false(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """
        TC-005-03: call_command("seed_dev") under @override_settings(DEBUG=False).
        Asserts CommandError is raised with exact message "seed_dev only runs with DEBUG=true".
        """
        monkeypatch.setenv("DEV_SEED_PASSWORD", "ValidPassword123!")

        with override_settings(DEBUG=False):
            with pytest.raises(CommandError, match=r"^seed_dev only runs with DEBUG=true$"):
                call_command("seed_dev")

        assert not User.objects.filter(email="test@example.com").exists()
