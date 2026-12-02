"""
Tests for Django settings configuration and service integration (Milestone 3 / US-003).

Test cases:
- TC-003-01: Integration check for PostgreSQL vendor & database configuration parsing.
- TC-003-02: Unit check importing settings with monkeypatched MAX_UPLOAD_MB_PDF=7.
- TC-003-03: Subprocess unit check verifying DJANGO_SECRET_KEY is mandatory when DJANGO_DEBUG=false.
- Additional tests: Verifying REPO_DIR, MEDIA_ROOT, REDIS_URL, CELERY_BROKER_URL,
  CELERY_RESULT_BACKEND, LLM_PROVIDER, ASSISTANT_HANDLE, ALLOWED_HOSTS, and domain
  upload limits defaults and types.
"""

import importlib
import os
import subprocess
import sys
from pathlib import Path

import environ
import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import connection

import config.settings

# ==============================================================================
# TC-003-01: Database Vendor and Configuration
# ==============================================================================


@pytest.mark.django_db
def test_tc_003_01_database_vendor_postgresql():
    """
    TC-003-01 (Integration): Verify connection.vendor is 'postgresql' when running
    against a PostgreSQL database service.

    If tests run in an offline or bootstrap environment using the SQLite fallback
    (e.g., when Docker is unavailable locally), the live query assertion gracefully
    skips with an explanatory message while preserving test suite integrity.
    """
    if connection.vendor != "postgresql":
        pytest.skip(
            f"Active test database vendor is '{connection.vendor}', not 'postgresql'. "
            "TC-003-01 live integration check runs when Docker PostgreSQL container is active."
        )

    assert connection.vendor == "postgresql"
    assert connection.settings_dict["ENGINE"] == "django.db.backends.postgresql"


def test_tc_003_01_database_url_postgresql_config():
    """
    TC-003-01 (Configuration): Unit test verifying that DATABASE_URL postgres URI
    resolves to the PostgreSQL engine and parses credentials accurately.
    """
    env = environ.Env()
    db_config = env.db_url_config("postgres://review:change-me@localhost:5432/review")

    assert db_config["ENGINE"] == "django.db.backends.postgresql"
    assert db_config["NAME"] == "review"
    assert db_config["USER"] == "review"
    assert db_config["PASSWORD"] == "change-me"
    assert db_config["HOST"] == "localhost"
    assert db_config["PORT"] == 5432


def test_tc_003_01_database_url_fallback_when_unset(monkeypatch):
    """
    TC-003-01 (Fallback): When DATABASE_URL is unset in the environment,
    settings fall back to SQLite pointing to db.sqlite3 in BASE_DIR.
    """
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DJANGO_READ_DOTENV", "false")
    try:
        reloaded = importlib.reload(config.settings)
        db_default = reloaded.DATABASES["default"]
        assert db_default["ENGINE"] == "django.db.backends.sqlite3"
        assert Path(db_default["NAME"]) == reloaded.BASE_DIR / "db.sqlite3"
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_tc_003_01_database_url_fallback_when_empty_string(monkeypatch):
    """
    TC-003-01 (Fallback): When DATABASE_URL is set to an empty string,
    settings fall back to SQLite pointing to db.sqlite3 without UserWarning or dummy engine.
    """
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("DJANGO_READ_DOTENV", "false")
    try:
        reloaded = importlib.reload(config.settings)
        db_default = reloaded.DATABASES["default"]
        assert db_default["ENGINE"] == "django.db.backends.sqlite3"
        assert Path(db_default["NAME"]) == reloaded.BASE_DIR / "db.sqlite3"
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_tc_003_01_database_url_fallback_when_whitespace(monkeypatch):
    """
    TC-003-01 (Fallback): When DATABASE_URL is set to whitespace string,
    settings fall back to SQLite pointing to db.sqlite3.
    """
    monkeypatch.setenv("DATABASE_URL", "   ")
    monkeypatch.setenv("DJANGO_READ_DOTENV", "false")
    try:
        reloaded = importlib.reload(config.settings)
        db_default = reloaded.DATABASES["default"]
        assert db_default["ENGINE"] == "django.db.backends.sqlite3"
        assert Path(db_default["NAME"]) == reloaded.BASE_DIR / "db.sqlite3"
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_tc_003_01_database_url_empty_subprocess_migration_check():
    """
    TC-003-01 (Subprocess Integration): Verify manage.py showmigrations runs cleanly
    with exit code 0 when DATABASE_URL="" and DJANGO_READ_DOTENV=false.
    """
    backend_dir = Path(__file__).resolve().parent.parent.parent
    env = os.environ.copy()
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    env["DJANGO_READ_DOTENV"] = "false"
    env["DATABASE_URL"] = ""

    result = subprocess.run(
        [sys.executable, "manage.py", "showmigrations"],
        cwd=str(backend_dir),
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.returncode == 0, f"showmigrations failed with output: {result.stderr}"
    assert "ImproperlyConfigured" not in result.stderr
    assert "UserWarning" not in result.stderr


# ==============================================================================
# TC-003-02: Dynamic Environment Parsing (Upload Limits)
# ==============================================================================


def test_tc_003_02_max_upload_mb_pdf_from_env(monkeypatch):
    """
    TC-003-02 (Unit): Import settings with monkeypatched MAX_UPLOAD_MB_PDF="7",
    verifying settings.MAX_UPLOAD_MB_PDF == 7 as an integer.
    """
    monkeypatch.setenv("MAX_UPLOAD_MB_PDF", "7")
    try:
        reloaded_settings = importlib.reload(config.settings)
        assert reloaded_settings.MAX_UPLOAD_MB_PDF == 7
        assert isinstance(reloaded_settings.MAX_UPLOAD_MB_PDF, int)
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


# ==============================================================================
# TC-003-03: Secret Key Production Enforcement
# ==============================================================================


def test_tc_003_03_secret_key_required_in_production_subprocess():
    """
    TC-003-03 (Unit / Subprocess): Run subprocess `python -c "import django; django.setup()"`
    with DJANGO_DEBUG=false and no DJANGO_SECRET_KEY.
    Verifies non-zero exit code (exit code 1) and error output mentioning SECRET_KEY.
    """
    backend_dir = Path(__file__).resolve().parent.parent.parent

    env = os.environ.copy()
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    env["DJANGO_DEBUG"] = "false"
    env["DJANGO_READ_DOTENV"] = "false"
    env.pop("DJANGO_SECRET_KEY", None)

    cmd = [sys.executable, "-c", "import django; django.setup()"]
    result = subprocess.run(
        cmd,
        cwd=str(backend_dir),
        capture_output=True,
        text=True,
        env=env,
    )

    assert result.returncode != 0, (
        f"Subprocess should fail without SECRET_KEY. Output: {result.stdout}"
    )
    combined_output = result.stderr + result.stdout
    assert "SECRET_KEY" in combined_output
    assert "ImproperlyConfigured" in combined_output


def test_tc_003_03_secret_key_empty_string_rejected_in_production(monkeypatch):
    """Empty string DJANGO_SECRET_KEY in production must raise ImproperlyConfigured."""
    monkeypatch.setenv("DJANGO_DEBUG", "false")
    monkeypatch.setenv("DJANGO_SECRET_KEY", "")
    monkeypatch.setenv("DJANGO_READ_DOTENV", "false")
    try:
        with pytest.raises(ImproperlyConfigured, match="DJANGO_SECRET_KEY must be set"):
            importlib.reload(config.settings)
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_production_secret_key_allowed_when_provided(monkeypatch):
    """
    Verify that when DJANGO_DEBUG=false and a non-empty DJANGO_SECRET_KEY is provided,
    Django settings load successfully without raising ImproperlyConfigured.
    """
    monkeypatch.setenv("DJANGO_DEBUG", "false")
    monkeypatch.setenv("DJANGO_SECRET_KEY", "super-secret-production-key-999")
    monkeypatch.setenv("DJANGO_READ_DOTENV", "false")
    try:
        reloaded = importlib.reload(config.settings)
        assert reloaded.DEBUG is False
        assert reloaded.SECRET_KEY == "super-secret-production-key-999"
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


# ==============================================================================
# Additional Coverage: REPO_DIR, MEDIA_ROOT, REDIS_URL, LLM_PROVIDER, ALLOWED_HOSTS, etc.
# ==============================================================================


def test_repo_dir_points_to_repo_root():
    """Verify REPO_DIR resolves to the top-level repository containing docker-compose.yml."""
    repo_dir = config.settings.REPO_DIR
    assert repo_dir.is_dir()
    assert (repo_dir / "docker-compose.yml").is_file()
    assert (repo_dir / "backend").is_dir()
    assert (repo_dir / "frontend").is_dir()


def test_domain_upload_limits_defaults():
    """Verify default upload limit values per US-003 requirements."""
    assert config.settings.MAX_UPLOAD_MB_PDF == 20
    assert config.settings.MAX_UPLOAD_MB_DXF == 5
    assert config.settings.MAX_UPLOAD_MB_STEP == 500
    assert config.settings.MAX_UPLOAD_MB_REFERENCE == 50


def test_domain_upload_limits_custom_env(monkeypatch):
    """Verify upload limits accept custom integer overrides from environment."""
    monkeypatch.setenv("MAX_UPLOAD_MB_PDF", "30")
    monkeypatch.setenv("MAX_UPLOAD_MB_DXF", "15")
    monkeypatch.setenv("MAX_UPLOAD_MB_STEP", "1000")
    monkeypatch.setenv("MAX_UPLOAD_MB_REFERENCE", "100")
    try:
        reloaded = importlib.reload(config.settings)
        assert reloaded.MAX_UPLOAD_MB_PDF == 30
        assert isinstance(reloaded.MAX_UPLOAD_MB_PDF, int)
        assert reloaded.MAX_UPLOAD_MB_DXF == 15
        assert isinstance(reloaded.MAX_UPLOAD_MB_DXF, int)
        assert reloaded.MAX_UPLOAD_MB_STEP == 1000
        assert isinstance(reloaded.MAX_UPLOAD_MB_STEP, int)
        assert reloaded.MAX_UPLOAD_MB_REFERENCE == 100
        assert isinstance(reloaded.MAX_UPLOAD_MB_REFERENCE, int)
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_media_root_default_and_relative_resolution(monkeypatch):
    """
    Verify MEDIA_ROOT default points to repo root 'media' directory,
    and relative paths resolve to REPO_DIR.
    """
    expected_default = str(config.settings.REPO_ROOT / "media")
    assert str(config.settings.MEDIA_ROOT) == expected_default

    monkeypatch.setenv("MEDIA_ROOT", "./custom_media")
    try:
        reloaded = importlib.reload(config.settings)
        expected_custom = str((config.settings.REPO_DIR / "./custom_media").resolve())
        assert str(reloaded.MEDIA_ROOT) == expected_custom
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_media_root_empty_string_fallback(monkeypatch):
    """Verify MEDIA_ROOT falls back to REPO_DIR / 'media' when configured as empty string."""
    monkeypatch.setenv("MEDIA_ROOT", "")
    try:
        reloaded = importlib.reload(config.settings)
        expected_default = str(config.settings.REPO_ROOT / "media")
        assert str(reloaded.MEDIA_ROOT) == expected_default
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_media_root_absolute_path(monkeypatch, tmp_path):
    """Verify MEDIA_ROOT preserves absolute paths verbatim."""
    custom_abs_path = str(tmp_path / "custom_abs_media")
    monkeypatch.setenv("MEDIA_ROOT", custom_abs_path)
    try:
        reloaded = importlib.reload(config.settings)
        assert str(reloaded.MEDIA_ROOT) == custom_abs_path
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_redis_url_and_celery_configuration(monkeypatch):
    """Verify default REDIS_URL, CELERY_BROKER_URL, and CELERY_RESULT_BACKEND settings."""
    assert config.settings.REDIS_URL == "redis://localhost:6379/0"
    assert config.settings.CELERY_BROKER_URL == config.settings.REDIS_URL
    assert hasattr(config.settings, "CELERY_RESULT_BACKEND")
    assert config.settings.CELERY_RESULT_BACKEND == config.settings.REDIS_URL
    assert config.settings.CELERY_TASK_ALWAYS_EAGER is True  # Active under pytest

    custom_redis = "redis://custom-redis-host:6380/2"
    monkeypatch.setenv("REDIS_URL", custom_redis)
    try:
        reloaded = importlib.reload(config.settings)
        assert reloaded.REDIS_URL == custom_redis
        assert reloaded.CELERY_BROKER_URL == custom_redis
        assert reloaded.CELERY_RESULT_BACKEND == custom_redis
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_redis_url_empty_string_fallback(monkeypatch):
    """Verify REDIS_URL and CELERY URLs fall back to default when REDIS_URL is empty."""
    monkeypatch.setenv("REDIS_URL", "")
    try:
        reloaded = importlib.reload(config.settings)
        default_redis = "redis://localhost:6379/0"
        assert reloaded.REDIS_URL == default_redis
        assert reloaded.CELERY_BROKER_URL == default_redis
        assert reloaded.CELERY_RESULT_BACKEND == default_redis
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_llm_provider_default_and_override(monkeypatch):
    """Verify default LLM_PROVIDER is 'fake' (DR-08/US-006) and supports environment override."""
    assert config.settings.LLM_PROVIDER == "fake"

    monkeypatch.setenv("LLM_PROVIDER", "frontier")
    try:
        reloaded = importlib.reload(config.settings)
        assert reloaded.LLM_PROVIDER == "frontier"
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_assistant_handle_default_and_override(monkeypatch):
    """Verify default ASSISTANT_HANDLE is 'ai' and supports environment override."""
    assert config.settings.ASSISTANT_HANDLE == "ai"

    monkeypatch.setenv("ASSISTANT_HANDLE", "copilot")
    try:
        reloaded = importlib.reload(config.settings)
        assert reloaded.ASSISTANT_HANDLE == "copilot"
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)


def test_allowed_hosts_parsing(monkeypatch):
    """Verify DJANGO_ALLOWED_HOSTS comma-separated string parses into a python list."""
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "test.example.com,api.example.com,localhost")
    try:
        reloaded = importlib.reload(config.settings)
        assert "test.example.com" in reloaded.ALLOWED_HOSTS
        assert "api.example.com" in reloaded.ALLOWED_HOSTS
        assert "localhost" in reloaded.ALLOWED_HOSTS
    finally:
        monkeypatch.undo()
        importlib.reload(config.settings)
