from django.contrib.auth import get_user_model
from rest_framework import serializers

from teams.services import get_active_membership

User = get_user_model()


class LoginSerializer(serializers.Serializer):
    """Input serializer for session login credentials."""

    email = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class MeSerializer(serializers.ModelSerializer):
    """Serializer for the current user payload returned by /api/auth/me/ and /api/auth/login/."""

    role = serializers.SerializerMethodField()
    team = serializers.SerializerMethodField()
    has_usable_password = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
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
        ]
        read_only_fields = fields

    def _get_membership(self, obj):
        cache = getattr(self, "_membership_cache", None)
        if cache is None:
            cache = {}
            self._membership_cache = cache
        if obj.pk not in cache:
            cache[obj.pk] = get_active_membership(obj)
        return cache[obj.pk]

    def get_role(self, obj) -> str | None:
        """Return the user's active team membership role, or None if unassigned."""
        membership = self._get_membership(obj)
        return membership.role if membership is not None else None

    def get_team(self, obj) -> dict | None:
        """Return the user's active team summary, or None if unassigned."""
        membership = self._get_membership(obj)
        if membership is None:
            return None
        return {
            "id": str(membership.team.id),
            "name": membership.team.name,
            "plan": "internal",
        }

    def get_has_usable_password(self, obj) -> bool:
        return obj.has_usable_password()
