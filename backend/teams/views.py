from rest_framework import mixins, viewsets

from teams.permissions import CanListDrives
from teams.serializers import DriveSerializer
from teams.services import get_user_drives_context


class DriveViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """List the requesting user's team and personal drives (GET /api/drives/)."""

    permission_classes = [CanListDrives]
    serializer_class = DriveSerializer
    pagination_class = None

    def get_queryset(self):
        drives, membership, member_count = get_user_drives_context(self.request.user)
        self._drives_membership = membership
        self._drives_member_count = member_count
        return drives

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if not hasattr(self, "_drives_membership"):
            _, membership, member_count = get_user_drives_context(self.request.user)
            self._drives_membership = membership
            self._drives_member_count = member_count
        context["membership"] = self._drives_membership
        context["team_member_count"] = self._drives_member_count
        return context
