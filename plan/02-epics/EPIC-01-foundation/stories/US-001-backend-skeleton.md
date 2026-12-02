# US-001 Backend skeleton with custom User model and health endpoint
Epic: EPIC-01 Foundation / Product: both / Status: DONE (2026-11-07: verified all 11 tests pass, ruff clean, zero migration drift)
Suggested model tier: small-ok — standard Django project setup with exact file list.
Size: S

## Story
As a developer, I want a Django project with a custom User model and a health endpoint, so that every later story has a stable base and user-related migrations never need rewriting.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Django + DRF backend | tech-stack.md DR-01 | ASSUMED (decision) | High |
| Email is the username; integer user id | data-model.md User (EV `"id": 6173`, `"username": "<email>"`) | OBSERVED | High |
| User fields first_name, last_name, language, email_on_new_review, avatar, onboarding_completed | data-model.md User (EV `me` payload) | OBSERVED | High |
| `GET /api/health/` | api-catalogue.md | ASSUMED | High |

## Detailed requirements
### API
`GET /api/health/` → 200 `{"status": "ok", "db": true}`. If the DB query fails → 503 `{"status": "error", "db": false}`. No authentication required. [ASSUMED]
### Data
- App `accounts` with `User(AbstractUser)`: `username = None`; `email = EmailField(unique=True)`; `USERNAME_FIELD = "email"`; `REQUIRED_FIELDS = []`; custom manager with `create_user(email, password=None, **extra)` and `create_superuser`. [OBSERVED email-as-username, EV]
- Extra fields: `language` CharField(max 10, default `"en"`), `email_on_new_review` Bool default True, `avatar` CharField(max 500, blank), `onboarding_completed` Bool default False, `sso_linked` Bool default False. [OBSERVED fields EV; `sso_linked` ASSUMED replacement for `google_linked`]
- Primary key stays the default integer `id`. [OBSERVED]
- `AUTH_USER_MODEL = "accounts.User"` set **before** running `makemigrations` the first time.
- Settings for this story may use SQLite as a temporary default; US-003 switches to `DATABASE_URL`.
### Layout
`backend/pyproject.toml` (uv; deps: django>=5.2,<5.3, djangorestframework, pytest, pytest-django), `backend/manage.py`, `backend/config/{settings.py,urls.py,wsgi.py}`, `backend/core/views.py` (health), `backend/accounts/{models.py,managers.py,admin.py,apps.py,migrations/}`, `backend/pytest.ini` or `[tool.pytest.ini_options]` with `DJANGO_SETTINGS_MODULE=config.settings`.
### Permissions
Health endpoint: `AllowAny`. DRF default permission: `IsAuthenticated` (so later endpoints are closed by default). Default authentication: `SessionAuthentication` only.

## Acceptance criteria
1. Given a clean checkout, when I run `cd backend && uv sync && uv run python manage.py migrate`, then migrations apply without error and `accounts.0001_initial` exists.
2. Given the server runs, when I `GET /api/health/`, then I receive 200 `{"status":"ok","db":true}`.
3. Given `User.objects.create_user(email="a@x.test", password="pw")`, then `user.username` does not exist as a field, `user.email == "a@x.test"` and `user.check_password("pw")` is true.
4. Given a user with the same email exists, when another is created, then an `IntegrityError` is raised.
5. `REST_FRAMEWORK` defaults are SessionAuthentication + IsAuthenticated.

## Out of scope
Login endpoints (US-010), Postgres/Redis config (US-003), any other app.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-001-01 | integration | `client.get("/api/health/")` | 200, body `{"status":"ok","db":true}` |
| TC-001-02 | unit | `create_user(email="a@x.test", password="pw")` | email stored lower-cased domain (Django `normalize_email`), password hashed |
| TC-001-03 | unit | create two users with same email | `IntegrityError` |
| TC-001-04 | unit | `create_superuser(email, pw)` | `is_staff` and `is_superuser` True |
| TC-001-05 | unit | `create_user(email="")` | `ValueError` |
| TC-001-06 | unit | new user defaults | `language=="en"`, `email_on_new_review is True`, `onboarding_completed is False` |

## Agent hints
1. `cd backend && uv init --app` (or write `pyproject.toml` by hand), add dependencies with `uv add`.
2. `uv run django-admin startproject config .` then `uv run python manage.py startapp accounts` and `startapp core`.
3. Write `accounts/models.py` + `managers.py` and set `AUTH_USER_MODEL` **before any migrate**.
4. Write the tests (TC-001-01..06) in `accounts/tests/test_user.py` and `core/tests/test_health.py`; run, see them fail.
5. Implement the health view (`connection.cursor().execute("SELECT 1")` in try/except) and route `api/health/` in `config/urls.py`.
6. `uv run python manage.py makemigrations accounts && uv run python manage.py migrate`.
- Files: `backend/config/settings.py`, `backend/config/urls.py`, `backend/accounts/models.py`, `backend/accounts/managers.py`, `backend/core/views.py` (+ generated files and tests).
- Pattern: Django docs "Using a custom user model when starting a project".
- Avoid: running `migrate` before `AUTH_USER_MODEL` is set; adding `phone`, `organization`, `marketing_opt_in` (excluded in data-model.md); adding JWT.
- Verify: `cd backend && uv run pytest -q` · `uv run python manage.py makemigrations --check --dry-run`
- Stop and log a question if the organisation's Python version is not 3.12.

## Dependencies
- Stories: none
- Data or decisions: none

## Context pack
- this story file
- plan/01-architecture/data-model.md (User)
- plan/01-architecture/architecture.md §5
