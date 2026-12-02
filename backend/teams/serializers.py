from rest_framework import serializers

from teams.models import Drive, DriveKind, TeamRole


class DriveSerializer(serializers.ModelSerializer):
    """Serializer for GET /api/drives/ items."""

    role = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    external = serializers.SerializerMethodField()
    externals = serializers.SerializerMethodField()

    class Meta:
        model = Drive
        fields = [
            "id",
            "kind",
            "name",
            "role",
            "member_count",
            "external",
            "externals",
        ]
        read_only_fields = fields

    def get_role(self, obj: Drive) -> str:
        if obj.kind == DriveKind.PERSONAL:
            return "owner"
        membership = self.context.get("membership")
        if membership is not None and membership.role == TeamRole.ADMIN:
            return "owner"
        return "editor"

    def get_member_count(self, obj: Drive) -> int:
        if obj.kind == DriveKind.TEAM:
            return self.context.get("team_member_count", 0)
        return 0

    def get_external(self, obj: Drive) -> bool:
        return False

    def get_externals(self, obj: Drive) -> list:
        return []
