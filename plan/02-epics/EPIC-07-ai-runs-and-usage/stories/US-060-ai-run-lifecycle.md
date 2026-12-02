# US-060 AI run model, lifecycle, status API (fake provider)
Epic: EPIC-07 AI runs and usage / Product: both / Status: READY
Suggested model tier: frontier-recommended — the run framework is reused by four features; state handling must be robust.
Size: M

## Story
As an engineer, I want to start an AI review and follow its progress, so that I know when findings are ready or why it failed.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/versions/{id}/ai-review/ {review_profile_id}` → 201 `{id, file_version, status:"pending", ai_model, depth, cache_hit}` | P3 §2.3 | OBSERVED | High |
| `GET /api/ai-review/{id}/status/` → `{id, file_version, status, started_at, completed_at, results, ai_model, model_label (an observed model/version label field), depth, credits_charged, credits_remaining}` | P3 §2.3 | OBSERVED | High |
| Status values pending, running, completed, failed | P1 §2.9; P2 §2.3 | OBSERVED | High |
| Run summary on drawing versions: `ai_review_runs[] {id, review_profile_id, review_profile_name, custom_instructions, reference_document_names, prior_ai_findings_in_context, depth, created_at, completed_at, findings_count}` | EV drawing detail | OBSERVED | High |
| Deep review costs 10 credits | P3 §2.3 (`credits_charged: 10`) | OBSERVED | High |
| `kind`, `error`, token fields | data-model.md | ASSUMED | — |

## Detailed requirements
### Data (app `ai`)
`AIRun` with the fields in data-model.md: `id, file_version FK, kind (drawing_review|model_review|assistant_reply|profile_draft), status, review_profile FK null, review_profile_name, custom_instructions, review_mode (default "thorough"), reference_document_names [], prior_ai_findings_in_context false, results JSON null, ai_model, model_label, cache_hit false, created_by, created_at, started_at, completed_at, error "", tokens_in, tokens_out, duration_ms, usage_units`.
### Handlers
`ai/handlers.py`: `HANDLERS: dict[kind, callable(run) -> dict]`. This story registers `drawing_review` with a placeholder handler that calls `get_provider("drawing_review").complete_json(...)` with a fixed prompt and returns `{"summary","recommendation","findings":[]}` from the provider data. US-071 replaces it; US-103 adds `model_review`.
### Service `ai/services.py`
- `start_review(version, user, review_profile_id=None, custom_instructions=None, review_mode="thorough") -> AIRun`: validates (see API), snapshots profile name and instructions, sets `usage_units = settings.AI_USAGE_UNITS[kind][review_mode]` (default `{"drawing_review":{"thorough":10}}`, starting value chosen by us, tunable), creates a run (`pending`), calls the usage hook (US-061; no-op until then), enqueues `ai.tasks.execute_run(run_id)` on queue `ai` (or `gpu` if the feature's provider is `local`).
- Task `execute_run`: `running` + `started_at` → handler → on success store `results`, tokens, model, `completed`, `completed_at`; on `AIProviderError` or any exception → `failed`, `error` = safe message (exceptions other than `AIProviderError` → "The review failed. Please try again."). Celery `soft_time_limit=600`. A run already `completed`/`failed` is never re-executed.
### API
- `POST /api/versions/<id>/ai-runs/` body `{review_profile_id?, custom_instructions? (≤5000), review_mode?}` → 201 with the trigger shape (+ `kind`). Errors: version still converting (`pdf_status` or `glb_status` pending/running) → 409; `review_mode` other than `"thorough"` → 400 until US-077; profile from another team or wrong `file_kind` → 400; another run of the same kind `pending|running` on the version → 409 `{"detail":"A review is already running."}`. billing_admin → 403; other team → 404.
- `GET /api/ai-runs/<id>/` → observed status shape; `ai_model` = provider model name, `model_label` = `settings.AI_MODEL_LABEL` (default `"1.0"`), `remaining_units` = null until US-062; `error` included when failed.
- ReviewFile detail (US-030 serializer) gains `ai_review_runs[]` with the observed summary fields (`findings_count` = `len(results.findings)`), newest first; `has_successful_ai_review` = any completed `drawing_review`/`model_review` run.

## Acceptance criteria
1. Given the fake provider, when I POST a review, then I get 201 pending, and after the job the status endpoint shows completed with `results.summary`.
2. Given the provider raises `AIProviderError("x")`, then status is failed with `error: "x"`.
3. Given a review already pending on the version, a second POST returns 409.
4. Given a DXF still converting, POST returns 409.
5. The file detail lists the run with `findings_count`.
6. Other team → 404; billing_admin → 403.

## Out of scope
Prompt and findings materialisation (US-071, US-072); UI (US-073); usage events (US-061).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-060-01 | integration | POST (eager jobs, fake) | 201 pending; then completed |
| TC-060-02 | integration | handler raises AIProviderError | failed, error text |
| TC-060-03 | integration | handler raises ValueError | failed, generic error |
| TC-060-04 | integration | second POST while pending | 409 |
| TC-060-05 | integration | converting version | 409 |
| TC-060-06 | integration | `review_mode: "quick"` | 400 |
| TC-060-07 | integration | profile of another team | 400 |
| TC-060-08 | integration | other team / billing_admin | 404 / 403 |
| TC-060-09 | unit | `execute_run` on completed run | no-op |
| TC-060-10 | integration | file detail | `ai_review_runs[0].findings_count` |

## Agent hints
1. Tests in `ai/tests/test_runs.py` with `JOBS_EAGER`/`CELERY_TASK_ALWAYS_EAGER` and the fake provider.
2. Model + migration, `services.start_review`, `tasks.execute_run`, `handlers.py`, views + urls; extend the file serializer.
- Files: backend/ai/models.py, services.py, tasks.py, handlers.py, views.py (+ urls.py, files/serializers.py small edit).
- Avoid: calling the provider in the view; storing API errors with secrets; a second status enum.
- Verify: `cd backend && uv run pytest ai -q`; migration check.

## Dependencies
US-006, US-007, US-030.

## Context pack
- this story; plan/01-architecture/architecture.md §4.2; backend/ai/providers/; backend/core/jobs.py
