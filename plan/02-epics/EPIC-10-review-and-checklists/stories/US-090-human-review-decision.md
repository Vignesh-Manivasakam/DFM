# US-090 Human review decision on a version
Epic: EPIC-10 Human review and checklists / Product: both / Status: READY
Suggested model tier: small-ok — one model already exists (from US-072); this adds a create endpoint, a derived field and a small sidebar panel.
Size: M

## Story
As a team member reviewing a drawing or model, I want to record my decision (approve, request changes, or comment) on a version, so that everyone can see whether the version is ready for release.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Review decision object fields: `id, drawing_version, decision, comment, is_ai, ai_recommendation, pen_version, ai_review_profile_name, ai_review_run, created_by, created_at, replies, reply_count, addressed_in_version_number, reactions, user_reactions, reaction_users` | EV `authenticated_query_cache_dump.json` query `["reviews", <version>]` | OBSERVED | High |
| `decision: "comment"` on the AI decision | same | OBSERVED | High |
| Human decision values `approve`, `request_changes` | `ai_recommendation` values (P3 §2.3, §2.6) and `Version.review_status` field (EV) | INFERRED | Medium |
| `GET /api/reviews/?version=` | EV query key `reviews` | OBSERVED | High |
| `POST /api/reviews/` | api-catalogue.md | INFERRED (from the object shape) | Medium |
| Version fields `review_status, reviewed_by, reviewed_at` | EV drawing detail | OBSERVED | High |
| `review_status` follows the latest human decision | — | INFERRED (field names) | Medium |
| UI layout of the decision panel | — | ASSUMED | — |

Observed AI decision (created by US-072):
```json
{"id":"bb7755e7-...","drawing_version":"6af21c56-...","decision":"comment",
 "comment":"The drawing is not ready for release: ...\n\nThe AI suggests requesting changes.",
 "is_ai":true,"ai_recommendation":"request_changes","pen_version":"2.2",
 "ai_review_profile_name":"a","ai_review_run":"ad0eb86b-...","created_by":null,
 "created_at":"2026-11-06T10:52:37.689399Z","replies":[],"reply_count":0,
 "addressed_in_version_number":null,"reactions":{},"user_reactions":[],"reaction_users":{}}
```

## Detailed requirements
### API
- `GET /api/reviews/?version={version_id}` → `200` list ordered by `created_at` ascending, same shape as above. This story keeps `replies: []`, `reply_count: 0`, `reactions: {}`, `user_reactions: []`, `reaction_users: {}` as constant empty values [ASSUMED: no reply or reaction feature for decisions in v1]. `version` missing → `400 {"detail":"version is required."}`.
- `POST /api/reviews/` body `{"version":"<uuid>","decision":"approve"|"request_changes"|"comment","comment":"<text, optional, max 5000>"}` → `201` with the created object (`is_ai: false`, `ai_recommendation: null`, `ai_review_run: null`, `created_by` = user summary `{id, first_name, last_name, email}`).
  - Invalid `decision` → `400 {"detail":"Invalid decision."}`.
  - `decision: "comment"` with empty `comment` → `400 {"detail":"A comment is required."}` [ASSUMED].
- `GET /api/drawings/{id}/` version objects now return `review_status` (`approve` | `request_changes` | `comment` | null), `reviewed_by` (user summary or null), `reviewed_at`.
### Data
- Reuse the `ReviewDecision` model from US-072 (`reviews/models.py`). If US-072 put it elsewhere, use that location; don't create a second model.
- In `reviews/services.py`, `create_human_decision(user, version, decision, comment)` creates the row, then sets `version.review_status = decision`, `reviewed_by = user`, `reviewed_at = now` [INFERRED]. AI decisions never touch these fields.
- No new migration unless the `Version` review fields are missing. They are in data-model.md; add them here if US-030 left them out.
### UI
- The viewer sidebar (from US-053) gets a "Review" section above the comments list (component `features/review/ReviewDecisions.tsx`):
  - A list of decisions: AI decisions get an "AI" badge and a "Suggests: Request changes" / "Suggests: Approve" line; human decisions show the author name, decision label (Approved / Changes requested / Commented), comment text and relative time.
  - Buttons "Approve", "Request changes", "Comment" open a small form with a textarea and Submit/Cancel.
  - Empty state: "No review decisions yet."
  - Loading state: skeleton lines. Error state: "Couldn't load review decisions." + Retry.
  - After submit: invalidate the `["reviews", versionId]` and `["drawing", drawingId]` queries.
- The version badge in the header (US-041) shows a small status chip when `review_status` is set: "Approved" (green) or "Changes requested" (orange) [ASSUMED].
### Permissions
- Roles `admin` and `member` (`can_work_on_drawings`) may list and create. `billing_admin` → 403.
- Version of another team → 404.

## Acceptance criteria
1. Given a version with an AI decision, when I GET `/api/reviews/?version=<id>`, then I get the AI decision with `is_ai: true`.
2. Given I'm a member, when I POST `{decision:"approve"}`, then I get 201, and the version's `review_status` is `approve` with me as `reviewed_by`.
3. Given two human decisions, when I fetch the drawing, then `review_status` equals the newer one.
4. Given an AI decision is created after a human one, when I fetch the drawing, then `review_status` is unchanged.
5. Given I'm a billing admin, when I POST, then I get 403.
6. Given a version of another team, when I GET or POST, then I get 404.
7. Given the viewer, when I click "Request changes", enter text and submit, then the decision appears in the list without a page reload.

## Out of scope
- Replies and reactions on decisions, review requests (US-091), notifications (US-094), `addressed_in_version_number` logic, editing or deleting decisions.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-090-01 | integration | GET list for a version with one AI decision | 200, 1 item, `is_ai` true |
| TC-090-02 | integration | POST approve as member | 201; version `review_status`="approve", `reviewed_by`=user |
| TC-090-03 | integration | POST approve then request_changes | `review_status`="request_changes" |
| TC-090-04 | unit | service creates AI decision after human | `review_status` unchanged |
| TC-090-05 | integration | POST decision="maybe" | 400 "Invalid decision." |
| TC-090-06 | integration | POST comment with empty text | 400 "A comment is required." |
| TC-090-07 | integration | POST as billing_admin | 403 |
| TC-090-08 | integration | GET/POST for other team's version | 404 |
| TC-090-09 | integration | GET without `version` | 400 |
| TC-090-10 | component | ReviewDecisions with MSW: empty list | shows "No review decisions yet." |
| TC-090-11 | component | submit "Request changes" form | POST called with the right body; list refetched |
| TC-090-12 | component | list error | shows error text and Retry |

## Agent hints
1. Write TC-090-01..09 in `backend/reviews/tests/test_decisions.py` and TC-090-10..12 in `frontend/src/features/review/ReviewDecisions.test.tsx`. Run them and confirm they fail.
2. Add `create_human_decision` to `reviews/services.py`.
3. Add the serializer and a ViewSet (list + create only) in `reviews/views.py` and `reviews/serializers.py`; register `/api/reviews/` in `reviews/urls.py`.
4. Add the `useReviews(versionId)` and `useCreateReview()` hooks (in `src/api/`, following existing hooks), then `ReviewDecisions.tsx`, mounted in the sidebar.
- Files: `backend/reviews/{services.py,serializers.py,views.py}`, `frontend/src/features/review/ReviewDecisions.tsx`, `frontend/src/api/useReviews.ts` (+ tests and URL registration).
- Pattern to copy: comments list and create from US-050/US-051; permission classes from `teams/permissions.py`.
- Avoid: changing `review_status` for AI decisions; adding reply/react endpoints; editing the US-072 AI decision code beyond reuse.
- Verify: `cd backend && uv run pytest reviews/tests/test_decisions.py -q` · `cd frontend && npm run test -- src/features/review/ReviewDecisions.test.tsx` · full suites, lint and types per CLAUDE.md.
- Stop and log a question if: the `ReviewDecision` model from US-072 has a different shape than data-model.md.

## Dependencies
- Stories: US-072 (ReviewDecision model, AI decision), US-053 (sidebar), US-041 (header badge).
- Data or decisions: none.

## Context pack
- this story file
- plan/01-architecture/data-model.md (ReviewDecision, Version)
- plan/01-architecture/api-catalogue.md (Reviews)
- backend/reviews/models.py, backend/comments/views.py (pattern), frontend/src/features/comments/ (sidebar)
