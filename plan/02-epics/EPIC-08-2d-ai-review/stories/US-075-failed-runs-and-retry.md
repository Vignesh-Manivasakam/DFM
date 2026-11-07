# US-075 Failed runs and retry
Epic: EPIC-08 2D AI review / Product: both / Status: READY
Suggested model tier: small-ok — reuses start_review.
Size: S

## Story
As an engineer, I want a clear message when a review fails and a way to retry, so that a temporary AI outage doesn't block me.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `failed` status exists | P1 §2.9; P2 §2.3 | OBSERVED | Medium |
| Vendor failure message and retry UI | — | Unknown (capture G3 step 7) | — |
| No silent switch to local models on outage | hardware-and-models.md §3 | plan decision | — |
| Stuck runs: a run in `pending|running` longer than 15 min counts as failed | — | ASSUMED | — |

## Detailed requirements
### Backend
- Retry = a normal new run: `POST /api/versions/<id>/ai-review/` with the same profile and instructions (the client sends them from the failed run's `review_profile_id`/`custom_instructions`). The failed run was refunded (US-061).
- Stale-run sweep: management command `uv run python manage.py fail_stale_runs` and a Celery beat-free approach: `start_review` and the status endpoint both call `ai.services.fail_if_stale(run)` which marks `pending|running` runs older than `AI_RUN_STALE_MINUTES` (default 15) as failed with error "The review timed out." (and refunds). The 409 "already running" check ignores stale runs after marking them.
- Error texts users may see (from `AIProviderError`): "AI provider is not configured.", "The AI response could not be read.", "The review timed out.", "Drawings with more than 10 pages are not supported yet.", generic "The review failed. Please try again."
### UI
Failed progress card (US-073): red, shows `error`, buttons "Try again" (starts a new run with the same settings) and "Dismiss" (hides the card for this session).

## Acceptance criteria
1. A failed run shows its message and a "Try again" button that creates a new run with the same profile.
2. A run stuck in running for more than 15 minutes is shown as failed after the next status poll.
3. A stuck run doesn't block starting a new one.

## Out of scope
Automatic retries of AI calls beyond the adapter's single JSON retry.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-075-01 | unit | `fail_if_stale` with run 16 min old (freezegun) | failed, refund event |
| TC-075-02 | integration | start review while a stale run exists | 201 |
| TC-075-03 | integration | status of stale run | failed, "The review timed out." |
| TC-075-04 | component | failed card, click Try again (MSW) | POST with same profile id |

## Agent hints
1. Tests in `ai/tests/test_stale.py`, `features/review/RunProgressCard.test.tsx`.
- Files: backend/ai/services.py, views.py, management/commands/fail_stale_runs.py; frontend/src/features/review/RunProgressCard.tsx.
- Verify: `cd backend && uv run pytest ai usage -q`; `cd frontend && npm run test -- src/features/review`.

## Dependencies
US-073.

## Context pack
- this story; backend/ai/services.py; backend/usage/services.py
