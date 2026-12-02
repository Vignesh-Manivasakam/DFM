from django.db import connection
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """
    Public health check endpoint:
    GET /api/health/ -> 200 {"status": "ok", "db": true}
    If the database is unreachable -> 503 {"status": "error", "db": false}
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, *args, **kwargs):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                row = cursor.fetchone()
                if row is None:
                    raise RuntimeError("Database query returned no data.")
            return Response({"status": "ok", "db": True}, status=status.HTTP_200_OK)
        except Exception:
            return Response(
                {"status": "error", "db": False},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
