# EPIC-07 AI runs and usage
Product: both

## Goal
One framework for every AI job (2D review, 3D review, assistant answer, profile draft): a run record with a status lifecycle, a status endpoint the client polls, cost tracking, and a team usage ledger with a page.

## Scope
In: AIReviewRun model and lifecycle; `POST /api/versions/{id}/ai-review/` and `GET /api/ai-review/{id}/status/` with a pluggable handler per run kind (the fake handler for now); usage events and `GET /api/team/ai-usage/`; usage page; quotas once OQ-05 is decided.
Out: the 2D prompt and findings (EPIC-08), 3D review (EPIC-11), payments (scope §5).

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-060 | AI run model, lifecycle, status API (fake provider) | READY |
| US-061 | Usage ledger and team usage API | READY |
| US-062 | Team AI quotas | DECISION-NEEDED (OQ-05) |
| US-063 | Usage page | READY |

## Exit criteria
- With `LLM_PROVIDER=fake`, a run goes pending → running → completed through the worker; a provider error ends in failed with a readable `error`.
- Each completed run adds exactly one usage event; the usage page lists it.

## Runnable milestone
Trigger a fake run from the API and watch the status endpoint change.
