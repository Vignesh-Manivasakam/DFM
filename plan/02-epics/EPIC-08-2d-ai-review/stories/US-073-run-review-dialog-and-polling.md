# US-073 Run-review dialog, progress polling, results refresh
Epic: EPIC-08 2D AI review / Product: A / Status: READY
Suggested model tier: small-ok — a dialog and a polling hook.
Size: M

## Story
As an engineer, I want to start an AI review from the viewer and see progress until findings appear, so that I don't have to reload the page.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Polling every 2–3 s until completed/failed | P3 §1.1; P1 §3.10 | OBSERVED | High |
| Deep review took ~34 s | P3 §2.3 timestamps | OBSERVED | High |
| "Reviewers" button in the viewer header | EV viewer screenshot | OBSERVED | High |
| AI summary card in the right panel ("AI Review — Complete — Issues found") | EV home screenshot (marketing demo) | OBSERVED (demo) | Medium |
| "Did I catch what matters?" feedback prompt | E §G3; EV `evidence/authenticated_query_cache_dump.json` (a feedback cache key seen in the reference capture) | OBSERVED (key) | Low |

## Detailed requirements
### UI
- Header button "AI review" (replaces the US-041 placeholder) opens a dialog: profile select (filled in US-086; until then shows only "General analysis"), optional "Extra instructions for this run" textarea (≤5000), credit note "Uses 10 credits" (from settings via `/api/auth/me/`-independent constant in `strings.ts`), "Start review" button.
- On start: `POST /api/versions/<id>/ai-review/`; the dialog closes; the comments sidebar shows a progress card "AI review running… (elapsed m:ss)".
- Hook `useAiRun(runId)`: `GET /api/ai-review/<id>/status/` with `refetchInterval` 2000 ms while `pending|running`, stops otherwise.
- On `completed`: invalidate `["comments", versionId]`, `["reviews", versionId]`, `["drawing", id]`; the progress card becomes a summary card with the AI decision text (from reviews) and "N findings".
- On `failed`: card shows the `error` text (US-075 adds retry).
- On page reload during a run: the latest run in `drawing.latest_version.ai_review_runs` with no `completed_at`… use status endpoint for runs from the detail where status is pending/running (add `status` to the run summary serializer in US-060 if missing — it's listed there as `ai_review_runs[]` fields; add `status` [ASSUMED field]).
- 409 responses show their `detail` in the dialog.
### Feedback prompt
Out of scope here (payload shape for the feedback cache key seen in `evidence/authenticated_query_cache_dump.json` is unknown).

## Acceptance criteria
1. Starting a review shows the running card within 1 s; with the fake provider and eager jobs, the card turns into a summary and pins appear without reload.
2. Polling stops after completion (no further status requests).
3. Reloading during a run resumes the progress card.
4. A 409 "A review is already running." shows in the dialog.

## Out of scope
Profiles list (US-086); retry (US-075); multi-page navigation (US-078).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-073-01 | component | start (MSW 201 → status pending, pending, completed) | running card, then summary; comments refetched |
| TC-073-02 | unit | `useAiRun` refetchInterval for completed | false |
| TC-073-03 | component | MSW 409 | detail shown in dialog |
| TC-073-04 | component | detail with a running run | progress card on mount |
| TC-073-05 | e2e | seeded PDF, fake provider, start review | pins appear, summary card shown |

## Agent hints
1. Component tests in `features/review/RunReviewDialog.test.tsx` and `features/review/RunProgressCard.test.tsx`.
2. Build `useAiRun.ts`, `useStartReview()`, the dialog, the card; mount the card at the top of the comments sidebar.
- Files: frontend/src/api/useAiRun.ts, src/features/review/RunReviewDialog.tsx, RunProgressCard.tsx, strings.ts, src/features/viewer/ViewerHeader.tsx.
- Verify: `cd frontend && npm run test -- src/features/review`; `npx playwright test e2e/ai-review.spec.ts`.

## Dependencies
US-072, US-053.

## Context pack
- this story; frontend/src/features/comments/CommentsSidebar.tsx; frontend/src/api/useComments.ts
