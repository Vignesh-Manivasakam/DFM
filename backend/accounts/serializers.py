from django.contrib.auth import get_user_model
from rest_framework import serializers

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

    def get_role(self, obj) -> str | None:
        """Role is derived from team membership (null until US-020)."""
        return None

    def get_team(self, obj) -> dict | None:
        """Team is derived from team membership (null until US-020)."""
        return None

    def get_has_usable_password(self, obj) -> bool:
        return obj.has_usable_password()
