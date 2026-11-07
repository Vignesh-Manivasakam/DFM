# US-003 Local Postgres and Redis, env-based settings
Epic: EPIC-01 Foundation / Product: both / Status: READY
Suggested model tier: small-ok — config files only.
Size: S

## Story
As a developer, I want Postgres and Redis running locally and all settings read from environment variables, so that dev, test and production use the same code without secrets in files.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| PostgreSQL 16 | tech-stack.md DR-03 | ASSUMED (decision) | High |
| Redis as Celery broker | DR-04 (PROVISIONAL, OQ-03) | ASSUMED | Medium |
| Docker Compose on the PC | DR-14 (PROVISIONAL, OQ-03) | ASSUMED | Medium |
| No keys in files | CLAUDE.md §9 | ASSUMED (rule) | High |

## Detailed requirements
### Files
- `docker-compose.yml` at the repo root with services:
  - `db`: `postgres:16`, env `POSTGRES_DB=review`, `POSTGRES_USER=review`, `POSTGRES_PASSWORD=${POSTGRES_PASSWORD}`, port `5432:5432`, named volume `pgdata`, healthcheck `pg_isready`.
  - `redis`: `redis:7`, port `6379:6379`.
- `.env.example` (committed) listing every key with a safe placeholder and a comment: `DJANGO_SECRET_KEY=change-me`, `DJANGO_DEBUG=true`, `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1`, `DATABASE_URL=postgres://review:change-me@localhost:5432/review`, `POSTGRES_PASSWORD=change-me`, `REDIS_URL=redis://localhost:6379/0`, `MEDIA_ROOT=./media`, `LLM_PROVIDER=fake`, `DEV_SEED_PASSWORD=`, `MAX_UPLOAD_MB_PDF=20`, `MAX_UPLOAD_MB_DXF=5`, `MAX_UPLOAD_MB_STEP=500`, `MAX_UPLOAD_MB_REFERENCE=50`, `ASSISTANT_HANDLE=ai`.
  Limits OBSERVED P1 §2.3 and settings screen text (EV); configurable per OQ-15.
- `.gitignore`: `.env`, `media/`, `node_modules/`, `.venv/`, `dist/`, `__pycache__/`.
### Settings
- Add `django-environ` (or `environs`); `config/settings.py` reads `.env` from the repo root if present.
- `DATABASES["default"] = env.db("DATABASE_URL")`. Tests use the same server with Django's test database.
- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `MEDIA_ROOT`, `REDIS_URL`, `MAX_UPLOAD_MB_*`, `ASSISTANT_HANDLE` read from env with the defaults above **except** `SECRET_KEY`, which has no default when `DEBUG=false` (startup fails).
- Add `psycopg[binary]`.

## Acceptance criteria
1. Given `.env` copied from `.env.example` with a password set, when I run `docker compose up -d db redis`, then both containers are healthy.
2. When I run `uv run python manage.py migrate`, then tables are created in Postgres (not SQLite).
3. `GET /api/health/` returns `db: true` with Postgres up, and 503 `db: false` when `docker compose stop db`.
4. Given `DJANGO_DEBUG=false` and no `DJANGO_SECRET_KEY`, when Django starts, then it raises an `ImproperlyConfigured` error.
5. No real secret appears in any committed file.

## Out of scope
Celery app (US-007), production compose profile (US-132), MinIO.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-003-01 | integration | `pytest` with Postgres running | `connection.vendor == "postgresql"` |
| TC-003-02 | unit | import settings with env `MAX_UPLOAD_MB_PDF=7` | `settings.MAX_UPLOAD_MB_PDF == 7` (int) |
| TC-003-03 | unit | subprocess `python -c "import django; django.setup()"` with `DJANGO_DEBUG=false`, no secret | non-zero exit, message mentions SECRET_KEY |
| TC-003-04 | manual | `docker compose ps` | db and redis `healthy`/`running` |

## Agent hints
1. Write `docker-compose.yml`, `.env.example`, `.gitignore`.
2. Write TC-003-01..03 in `core/tests/test_settings.py`; run and see failures.
3. Change `config/settings.py` to read env.
- Files: `docker-compose.yml`, `.env.example`, `.gitignore`, `backend/config/settings.py`, `backend/pyproject.toml`.
- Avoid: committing `.env`; putting a real password in `.env.example`; reading env vars outside `settings.py`.
- Verify: `docker compose up -d db redis` · `cd backend && uv run python manage.py migrate && uv run pytest -q`
- Stop and log a question (OQ-03) if Docker Desktop is not allowed on the PC.

## Dependencies
- Stories: US-001
- Data or decisions: OQ-03 (PROVISIONAL default used)

## Context pack
- this story file
- plan/01-architecture/tech-stack.md DR-03, DR-04, DR-14
- backend/config/settings.py
