"""Management command to seed developer test user for local development and testing (US-005)."""

import os
from typing import Any

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from teams.services import ensure_default_team, ensure_user_workspace


class Command(BaseCommand):
    help = "Seeds local development database with standard test user (idempotent)."

    def handle(self, *args: Any, **options: Any) -> None:
        # Enforce DEBUG=True safety guard first
        if not getattr(settings, "DEBUG", False):
            raise CommandError("seed_dev only runs with DEBUG=true")

        # Read password from settings or environment; refuse unset or blank passwords
        raw_password = getattr(settings, "DEV_SEED_PASSWORD", None) or os.environ.get(
            "DEV_SEED_PASSWORD", ""
        )
        password = str(raw_password).strip() if raw_password else ""

        if not password:
            raise CommandError("DEV_SEED_PASSWORD is not set")

        User = get_user_model()
        seed_email = "test@example.com"

        user, created = User.objects.get_or_create(
            email=seed_email,
            defaults={
                "first_name": "Test",
                "last_name": "User",
                "is_active": True,
                "onboarding_completed": True,
            },
        )

        if not created:
            user.first_name = "Test"
            user.last_name = "User"
            user.is_active = True
            user.onboarding_completed = True

        user.set_password(password)
        user.save()

        ensure_default_team(admin_user=user)
        ensure_user_workspace(user)

        action = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{action} dev user '{user.email}'."))
