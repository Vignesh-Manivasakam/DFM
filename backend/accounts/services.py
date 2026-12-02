import hashlib

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.core.cache import cache
from django.http import HttpRequest
from rest_framework.exceptions import Throttled, ValidationError

User = get_user_model()

FAILED_LOGIN_LIMIT = 10
FAILED_LOGIN_WINDOW_SECONDS = 15 * 60
GENERIC_LOGIN_ERROR = "Invalid email or password."


def _login_throttle_key(email: str) -> str:
    """Return a cache-safe, case-insensitive key for tracking failed login attempts."""
    normalized = email.strip().lower()
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return f"auth_login_failures_{digest}"


def authenticate_and_login(request: HttpRequest, email: str, password: str):
    """
    Authenticate a user by email (case-insensitive) and password, enforcing the
    per-email failed-login rate limit (11th attempt within 15 minutes returns 429).
    """
    normalized_email = email.strip()
    throttle_key = _login_throttle_key(normalized_email)

    if cache.get(throttle_key, 0) >= FAILED_LOGIN_LIMIT:
        raise Throttled(detail="Too many failed login attempts. Please try again later.")

    candidate = User.objects.filter(email__iexact=normalized_email).first()
    lookup_email = candidate.email if candidate is not None else normalized_email
    user = authenticate(request, email=lookup_email, password=password)

    if user is None:
        cache.add(throttle_key, 0, timeout=FAILED_LOGIN_WINDOW_SECONDS)
        try:
            cache.incr(throttle_key)
        except ValueError:
            cache.set(throttle_key, 1, timeout=FAILED_LOGIN_WINDOW_SECONDS)
        raise ValidationError({"detail": GENERIC_LOGIN_ERROR})

    cache.delete(throttle_key)
    login(request, user)
    return user


def logout_user(request: HttpRequest) -> None:
    """Log out the current user and flush the session."""
    logout(request)
