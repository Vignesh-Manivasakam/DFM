"""
Django settings for DFM project.

Generated for Milestone 1 (US-001) and updated for Milestone 3 (US-003).
Environment-based settings using django-environ.
"""

import sys
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = BASE_DIR.parent
REPO_ROOT = REPO_DIR  # Backward-compatible alias

env = environ.Env(
    DJANGO_DEBUG=(bool, True),
    DJANGO_ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1"]),
    MAX_UPLOAD_MB_PDF=(int, 20),
    MAX_UPLOAD_MB_DXF=(int, 5),
    MAX_UPLOAD_MB_STEP=(int, 500),
    MAX_UPLOAD_MB_REFERENCE=(int, 50),
    ASSISTANT_HANDLE=(str, "ai"),
    LLM_PROVIDER=(str, "fake"),
    LLM_FRONTIER_BASE_URL=(str, "https://api.openai.com/v1"),
    LLM_FRONTIER_API_KEY=(str, ""),
    LLM_FRONTIER_MODEL=(str, "gpt-4o"),
    LLM_FRONTIER_VISION_MODEL=(str, "gpt-4o"),
    LLM_FRONTIER_EMBED_MODEL=(str, "text-embedding-3-large"),
    LLM_FRONTIER_API_STYLE=(str, "openai"),
    LLM_LOCAL_BASE_URL=(str, "http://localhost:11434/v1"),
    LLM_LOCAL_MODEL=(str, "llama3.1:8b"),
    LLM_LOCAL_EMBED_MODEL=(str, "nomic-embed-text"),
    AI_LOG_PROMPTS=(bool, False),
    CELERY_TASK_ALWAYS_EAGER=(bool, False),
    DEV_SEED_PASSWORD=(str, ""),
    DEFAULT_TEAM_NAME=(str, "Engineering"),
    DJANGO_READ_DOTENV=(bool, True),
)

# Read .env file from repository root if present and not explicitly disabled
if env.bool("DJANGO_READ_DOTENV", default=True):
    env_file = REPO_DIR / ".env"
    if env_file.is_file():
        environ.Env.read_env(env_file)

DEBUG = env.bool("DJANGO_DEBUG", default=True)

# Secret key validation:
# In debug mode: default to safe dev key.
# In non-debug mode: DJANGO_SECRET_KEY must be set and non-empty;
# otherwise raise ImproperlyConfigured.
if DEBUG:
    SECRET_KEY = env(
        "DJANGO_SECRET_KEY",
        default="django-insecure-dev-key-change-in-production",
    )
else:
    secret = env("DJANGO_SECRET_KEY", default="").strip()
    if not secret:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set when DJANGO_DEBUG=False.")
    SECRET_KEY = secret

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
# Ensure test requests via DRF APIClient / Django test Client succeed
if ("pytest" in sys.modules or DEBUG) and "testserver" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append("testserver")

DEV_SEED_PASSWORD = env("DEV_SEED_PASSWORD", default="")
DEFAULT_TEAM_NAME = env("DEFAULT_TEAM_NAME", default="Engineering").strip() or "Engineering"

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party apps
    "rest_framework",
    # Local apps
    "accounts.apps.AccountsConfig",
    "core.apps.CoreConfig",
    "teams.apps.TeamsConfig",
    "ai.apps.AiConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Database configuration
# US-003 connects via DATABASE_URL; falls back to SQLite for local development without Postgres
database_url = env("DATABASE_URL", default="").strip() or f"sqlite:///{BASE_DIR / 'db.sqlite3'}"
DATABASES = {"default": env.db_url_config(database_url)}

# Custom User Model - MUST be configured before first migration
AUTH_USER_MODEL = "accounts.User"

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static and Media files
STATIC_URL = "static/"
MEDIA_URL = "media/"
media_root_val = env("MEDIA_ROOT", default="").strip() or str(REPO_DIR / "media")
media_root_path = Path(media_root_val)
MEDIA_ROOT = (
    str(media_root_path)
    if media_root_path.is_absolute()
    else str((REPO_DIR / media_root_path).resolve())
)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Django REST Framework configuration
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}

# Session and CSRF cookie defaults for SPA session auth (US-010)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# Domain & upload limits (in Megabytes)
MAX_UPLOAD_MB_PDF = env.int("MAX_UPLOAD_MB_PDF", default=20)
MAX_UPLOAD_MB_DXF = env.int("MAX_UPLOAD_MB_DXF", default=5)
MAX_UPLOAD_MB_STEP = env.int("MAX_UPLOAD_MB_STEP", default=500)
MAX_UPLOAD_MB_REFERENCE = env.int("MAX_UPLOAD_MB_REFERENCE", default=50)

# ==============================================================================
# AI Provider Configuration (Milestone 4 / US-006)
# ==============================================================================
ASSISTANT_HANDLE = env("ASSISTANT_HANDLE", default="ai")
LLM_PROVIDER = env("LLM_PROVIDER", default="fake").strip().lower()

# Frontier LLM configuration (OpenAI / Anthropic via direct HTTP)
LLM_FRONTIER_BASE_URL = env("LLM_FRONTIER_BASE_URL", default="https://api.openai.com/v1").rstrip(
    "/"
)
LLM_FRONTIER_API_KEY = env("LLM_FRONTIER_API_KEY", default="").strip()
LLM_FRONTIER_MODEL = env("LLM_FRONTIER_MODEL", default="gpt-4o").strip()
LLM_FRONTIER_VISION_MODEL = env("LLM_FRONTIER_VISION_MODEL", default="gpt-4o").strip()
LLM_FRONTIER_EMBED_MODEL = env("LLM_FRONTIER_EMBED_MODEL", default="text-embedding-3-large").strip()
LLM_FRONTIER_API_STYLE = env("LLM_FRONTIER_API_STYLE", default="openai").strip().lower()

# Local LLM configuration (Ollama OpenAI-compatible endpoint)
LLM_LOCAL_BASE_URL = env(
    "LLM_LOCAL_BASE_URL",
    default=env("LLM_LOCAL_ENDPOINT", default="http://localhost:11434/v1"),
).rstrip("/")
LLM_LOCAL_MODEL = env("LLM_LOCAL_MODEL", default="llama3.1:8b").strip()
LLM_LOCAL_EMBED_MODEL = env("LLM_LOCAL_EMBED_MODEL", default="nomic-embed-text").strip()

# Prompt & response logging (DEBUG level; never logs keys or image bytes)
AI_LOG_PROMPTS = env.bool("AI_LOG_PROMPTS", default=False)

# Per-feature provider overrides
AI_FEATURE_DRAWING_REVIEW_PROVIDER = env("AI_FEATURE_DRAWING_REVIEW_PROVIDER", default=None)
AI_FEATURE_MODEL_REVIEW_PROVIDER = env("AI_FEATURE_MODEL_REVIEW_PROVIDER", default=None)
AI_FEATURE_ASSISTANT_REPLY_PROVIDER = env("AI_FEATURE_ASSISTANT_REPLY_PROVIDER", default=None)
AI_FEATURE_PROFILE_DRAFT_PROVIDER = env("AI_FEATURE_PROFILE_DRAFT_PROVIDER", default=None)
AI_FEATURE_REFERENCE_EMBED_PROVIDER = env("AI_FEATURE_REFERENCE_EMBED_PROVIDER", default=None)

# Redis and Celery configuration (US-003 / forward-compatible with US-007)
REDIS_URL = env("REDIS_URL", default="").strip() or "redis://localhost:6379/0"
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=False) or (
    "pytest" in sys.modules
)
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_TASK_TIME_LIMIT = 900
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
