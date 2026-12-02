# Test strategy

## 1. Principles
- **Tests first.** Every story lists test cases (`TC-<story>-<nn>`); agents write them before the code.
- **Offline and deterministic.** CI and local runs use `LLM_PROVIDER=fake`. No network calls, no real keys.
- **Permissions are always tested.** Every endpoint story has at least: unauthenticated → 401/403, wrong role → 403, another team's object → 404.
- **Observed contracts are pinned.** Where a payload shape is OBSERVED, a contract test asserts the field names and types, so parity drift is caught.

## 2. Levels and tools (matches DR-15)

| Level | Scope | Tool | Location | Runs |
|---|---|---|---|---|
| Unit (backend) | services, validators, prompt-output parsing, geometry helpers | pytest | `backend/<app>/tests/test_*.py` | every commit |
| API / integration | views + DB + permissions; jobs run eagerly (`CELERY_TASK_ALWAYS_EAGER=True` in test settings) | pytest-django + DRF `APIClient` + factory_boy | same | every commit |
| Pipeline | DXF→PDF, STEP→GLB, rasterisation, annotated PDF on fixture files | pytest + fixtures in `backend/tests/fixtures/` | same, marked `@pytest.mark.pipeline` | every commit (fixtures are small) |
| Unit / component (frontend) | hooks, overlay maths (percent ↔ pixel, cloud path), components with MSW-mocked API | Vitest + React Testing Library + MSW | `frontend/src/**/X.test.tsx` | every commit |
| End-to-end | user journeys across the real stack | Playwright (Chromium) | `frontend/e2e/*.spec.ts` | before merging an epic; nightly |
| AI quality | findings precision, recall, localisation hit rate, JSON validity, latency | eval harness (US-140) | `eval/` | on demand with real keys; never in CI |
| Manual parity | compare workflows with the live products | `parity-checklist.md` | — | per epic, by the product owner |
| Performance | large PDF/STEP budgets | US-134 scripts | `eval/perf/` | before release |

## 3. Test data
- **Fixture files** (committed, small, our own): `sample-1page.pdf`, `sample-3page.pdf` (generated with reportlab by a fixture helper), `sample.dxf` (generated with ezdxf), `plate-4holes.step` (generated with OCP in a helper: 80×60×5 mm with 4 × Ø4.2 holes → 10 faces), `not-a-pdf.pdf` (text bytes), `oversize` files created on the fly with sparse writes.
- **Factories:** `UserFactory`, `TeamFactory`, `MembershipFactory(role=...)`, `ReviewFileFactory`, `VersionFactory`, `CommentFactory`, `AIReviewRunFactory`.
- **Fake AI fixtures:** `backend/ai/fixtures/<feature>/<name>.json`, e.g. `drawing_review/two_findings.json`, `drawing_review/invalid_json.txt`, `assistant_reply/simple.json`.
- **E2E seed:** `uv run python manage.py seed_dev` creates `test@example.com` (password from `DEV_SEED_PASSWORD`), a second user in another team for isolation tests, and one uploaded sample drawing.
- **Evaluation set:** internal drawings and STEP files with labelled defects, kept outside git if confidential (`EVAL_DATA_DIR`). Format defined in US-140.
- No company drawings in fixtures or e2e.

## 4. Environments
| Env | Database | Jobs | AI |
|---|---|---|---|
| Unit/API tests | pytest test DB on the dev Postgres container | eager | fake |
| E2E | dev DB, reset with `manage.py flush --no-input && seed_dev` | real worker or eager setting `JOBS_EAGER=true` | fake |
| Eval | dev DB | real worker | frontier / local |

## 5. Commands
See `CLAUDE.md` §5. Full gate before marking a story DONE:
```
cd backend && uv run ruff check . && uv run ruff format --check . && uv run python manage.py makemigrations --check --dry-run && uv run pytest -q
cd ../frontend && npm run lint && npm run typecheck && npm run test
```

## 6. Coverage expectations
No percentage target. Each acceptance criterion maps to at least one test (traceability matrix). Services and parsers with branching logic get unit tests for every branch the story names.
