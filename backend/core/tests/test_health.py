from unittest.mock import patch

import pytest
from django.db import DatabaseError, OperationalError
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_tc_001_01_health_endpoint_success():
    """
    TC-001-01: Health check endpoint returns HTTP 200 and {"status": "ok", "db": true}
    when database is connected.
    """
    client = APIClient()
    response = client.get("/api/health/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok", "db": True}


@pytest.mark.django_db
def test_tc_001_02_health_endpoint_db_failure():
    """
    TC-001-02: Health check endpoint returns HTTP 503 and {"status": "error", "db": false}
    when database query fails.
    """
    client = APIClient()
    with patch("django.db.connection.cursor") as mock_cursor:
        mock_cursor.side_effect = OperationalError("Database connection lost")
        response = client.get("/api/health/")
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        assert response.json() == {"status": "error", "db": False}


@pytest.mark.django_db
def test_health_endpoint_db_generic_error():
    """DatabaseError during cursor execution returns HTTP 503."""
    client = APIClient()
    with patch("django.db.connection.cursor") as mock_cursor:
        mock_cursor.side_effect = DatabaseError("Generic database error")
        response = client.get("/api/health/")
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        assert response.json() == {"status": "error", "db": False}


@pytest.mark.django_db
def test_health_endpoint_no_authentication_required():
    """Verify health endpoint does not require credentials or session authentication."""
    client = APIClient()
    response = client.get("/api/health/")
    assert response.status_code in (status.HTTP_200_OK, status.HTTP_503_SERVICE_UNAVAILABLE)
