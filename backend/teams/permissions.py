from rest_framework.permissions import IsAuthenticated


class CanListDrives(IsAuthenticated):
    """
    US-020: Authenticated users (including billing_admin) may list their drives.
    Role-specific team and file restrictions are added in US-021+.
    """
