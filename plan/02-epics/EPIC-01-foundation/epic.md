# EPIC-01 Foundation
Product: both

## Goal
A runnable, testable empty application: a Django API, a React SPA, local Postgres and Redis, lint and test commands, an end-to-end harness, the AI provider adapter and the job wrapper. Every later story copies patterns created here.

## Scope
**In:** repo skeleton (`backend/`, `frontend/`, `docker-compose.yml`, `.env.example`); custom User model (must exist before the first migration); `/api/health/`; settings from environment variables; ruff, ESLint, Prettier, `tsc`; Playwright with a seeded dev user; `ai/providers` (fake, frontier, local); `core/jobs.py` + Celery.
**Out:** login and UI shell (EPIC-02), any business entity, production deployment (US-132), real AI prompts (EPIC-08).

## Stories (build order)
| ID | Title | Status | Size |
|---|---|---|---|
| US-001 | Backend skeleton with custom User model and health endpoint | READY | S |
| US-002 | Frontend skeleton showing API health | READY | S |
| US-003 | Local Postgres and Redis, env-based settings | READY | S |
| US-004 | Lint, format, typecheck and task commands | READY | S |
| US-007 | Job wrapper and Celery configuration | READY | S |
| US-006 | AI provider adapter (fake, frontier, local) | READY | M |
| US-005 | Playwright harness, dev seed command, smoke test | READY | S (needs US-010 from EPIC-02) |

## Exit criteria
- `cd backend && uv run pytest -q` and `cd frontend && npm run test` pass on a clean checkout after the install commands in `CLAUDE.md`.
- `GET /api/health/` returns `{"status":"ok","db":true}` against Postgres from `docker compose up -d db redis`.
- The SPA dev server shows "API: ok".
- `core.jobs.enqueue()` runs a task eagerly in tests and through a worker in dev.
- `get_provider("drawing_review")` returns the fake provider when `LLM_PROVIDER=fake`.
- After US-010: `npx playwright test e2e/smoke.spec.ts` passes.

## Runnable milestone
Open http://localhost:5173: the page shows the app title and "API: ok".
