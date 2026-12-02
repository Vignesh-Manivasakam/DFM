import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    """Unauthenticated DRF API client."""
    return APIClient()


@pytest.fixture
def user_factory(db):
    """Factory fixture for creating User instances."""
    from django.contrib.auth import get_user_model

    User = get_user_model()

    def _create_user(email="testuser@example.com", password="SecurePassword123!", **kwargs):
        return User.objects.create_user(email=email, password=password, **kwargs)

    return _create_user


@pytest.fixture
def standard_user(user_factory):
    """Standard non-staff active user fixture."""
    return user_factory(email="standard@example.com")


@pytest.fixture
def superuser(db):
    """Superuser fixture."""
    from django.contrib.auth import get_user_model

    User = get_user_model()
    return User.objects.create_superuser(
        email="admin@example.com",
        password="SuperSecureAdminPassword123!",
    )


@pytest.fixture
def auth_client(standard_user):
    """Pre-authenticated DRF API client using standard_user."""
    client = APIClient()
    client.force_authenticate(user=standard_user)
    return client


@pytest.fixture(autouse=True)
def configure_celery_test_mode(settings):
    """Ensure Celery runs synchronously and propagates exceptions across all test runs."""
    settings.CELERY_TASK_ALWAYS_EAGER = True
    settings.CELERY_TASK_EAGER_PROPAGATES = True
