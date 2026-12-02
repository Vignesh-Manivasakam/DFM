from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.serializers import LoginSerializer, MeSerializer
from accounts.services import authenticate_and_login, logout_user
from teams.services import ensure_user_workspace


class CsrfView(APIView):
    """Public endpoint that sets the csrftoken cookie for SPA requests."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @method_decorator(ensure_csrf_cookie)
    def get(self, request, *args, **kwargs):
        return Response(status=status.HTTP_204_NO_CONTENT)


class LoginView(APIView):
    """Authenticate via email/password and establish an HttpOnly session cookie."""

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        # SessionAuthentication only checks CSRF once a user is authenticated;
        # enforce CSRF explicitly on unauthenticated login requests as well.
        if not request.user or not request.user.is_authenticated:
            SessionAuthentication().enforce_csrf(request)

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate_and_login(
            request._request,
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        ensure_user_workspace(user)
        return Response(MeSerializer(user).data, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """Flush the active session. Requires authentication and CSRF."""

    def post(self, request, *args, **kwargs):
        logout_user(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """Return the authenticated user's profile payload."""

    def get(self, request, *args, **kwargs):
        return Response(MeSerializer(request.user).data, status=status.HTTP_200_OK)
