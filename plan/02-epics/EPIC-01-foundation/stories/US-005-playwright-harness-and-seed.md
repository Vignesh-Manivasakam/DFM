# US-005 Playwright harness, dev seed command, smoke test
Epic: EPIC-01 Foundation / Product: both / Status: DONE
Suggested model tier: small-ok — standard Playwright setup and one management command.
Size: S

## Story
As a developer, I want a seeded test user and an end-to-end smoke test, so that every epic can add browser tests that log in the same way.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Playwright for e2e | tech-stack.md DR-15 | ASSUMED (decision) | High |
| Seeded user `test@example.com`, password from env | architecture.md §6, CLAUDE.md §9 | ASSUMED | High |
| Login endpoint and page | US-010, US-011 | ASSUMED (our design) | High |

## Detailed requirements
### Management command `seed_dev` (app `accounts`)
- Reads `DEV_SEED_PASSWORD` from settings/env. If empty → print "DEV_SEED_PASSWORD is not set" and exit with code 1. Never hard-code a password.
- Refuses to run when `DEBUG=false` (exit 1, message "seed_dev only runs with DEBUG=true").
- Creates or updates user `test@example.com` (first_name "Test", last_name "User", `onboarding_completed=True`) with that password. Idempotent: running twice leaves one user.
- If the `teams` app exists (after US-020), team creation happens through the normal first-login path, not here.
### Playwright
- `frontend/playwright.config.ts`: `baseURL` from `E2E_BASE_URL` (default `http://localhost:5173`), Chromium only, `webServer` not used (servers are started by the developer/CI), `retries: 0` locally.
- `frontend/e2e/helpers.ts`: `login(page)` fills the login form (US-011) with `test@example.com` and `process.env.DEV_SEED_PASSWORD`, then waits for URL `/drawings` or the app shell.
- `frontend/e2e/smoke.spec.ts`: login → shell visible → logout → back on `/login`.
- `package.json` script `e2e`: `playwright test`.
- CI file (from US-004): add a job that starts Postgres, Redis, `runserver`, `npm run dev`, runs `seed_dev`, then `npx playwright test e2e/smoke.spec.ts`. Secret `DEV_SEED_PASSWORD` comes from the CI secret store.

## Acceptance criteria
- [x] 1. Given `DEV_SEED_PASSWORD` is set and `DEBUG=true`, when I run `uv run python manage.py seed_dev` twice, then exactly one user `test@example.com` exists and can log in.
- [x] 2. Given `DEV_SEED_PASSWORD` is empty, when I run `seed_dev`, then it exits with code 1 and the message above.
- [x] 3. Given `DEBUG=false`, when I run `seed_dev`, then it exits with code 1.
- [x] 4. Given API and SPA dev servers run, when I run `npx playwright test e2e/smoke.spec.ts`, then the test passes.

## Out of scope
Seeding teams, drawings or fixtures (later epics add their own factories); visual regression.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-005-01 | integration | `call_command("seed_dev")` twice with env set | one user, password valid |
| TC-005-02 | integration | env empty | `CommandError`/exit 1, message contains "DEV_SEED_PASSWORD" |
| TC-005-03 | integration | `DEBUG=False` via `override_settings` | refuses |
| TC-005-04 | e2e | `smoke.spec.ts` | login → shell → logout passes |

## Agent hints
1. Write TC-005-01..03 in `accounts/tests/test_seed_dev.py`; see them fail.
2. Implement `accounts/management/commands/seed_dev.py`.
3. `npm i -D @playwright/test && npx playwright install chromium`; write config, helper, smoke spec.
- Files: `backend/accounts/management/commands/seed_dev.py`, `frontend/playwright.config.ts`, `frontend/e2e/helpers.ts`, `frontend/e2e/smoke.spec.ts`, `.github/workflows/ci.yml`.
- Avoid: a default password in code, in `.env.example` or in the spec; logging the password.
- Verify: `cd backend && uv run pytest accounts/tests/test_seed_dev.py -q` · `cd frontend && npx playwright test e2e/smoke.spec.ts`
- Stop and log a question if the login form selectors from US-011 differ from labels "Email" / "Password" / button "Sign in".

## Dependencies
- Stories: US-002, US-003, US-010 (and US-011 for the smoke spec UI)
- Data or decisions: none

## Context pack
- this story file
- backend/accounts/models.py
- frontend/src/features/auth/LoginPage.tsx (after US-011)
