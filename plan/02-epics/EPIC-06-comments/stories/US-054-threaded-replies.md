# US-054 Threaded replies
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — one create endpoint and a reply list in the card.
Size: S

## Story
As a reviewer, I want to reply under a comment, so that the discussion about one issue stays together.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/comments/{id}/reply/ {text}` → 201 reply | P3 §2.4 | OBSERVED | High |
| Reply fields `id, text, source ("human"|"ai"), created_by, created_at, reference_citation, reactions, user_reactions, reaction_users` | EV comments query (`replies[]`) | OBSERVED | High |
| Replies are nested in the comment list | EV comments query | OBSERVED | High |

Reference & internal schema (captured vendor JSON omitted):
- Reference report: `LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md` §2.4 (comment reply transaction)
- Internal response schema (`POST /api/comments/{id}/reply/` -> `201`, per `data-model.md` `Reply` and `api-catalogue.md` `Comments`): returns `{id, text, source ("human" | "ai"), created_by, created_at, reference_citation, reactions, user_reactions, reaction_users, ai_mention_triggered, ai_questions_remaining}`. In this story `ai_mention_triggered` is always `false` and `ai_questions_remaining` is always `null` (populated later by US-076).

## Detailed requirements
### API
`POST /api/comments/<id>/reply/` body `{"text": "..."}` (trimmed, 1–5000 chars [ASSUMED]) → 201 reply object (US-050 reply serializer plus the two fields above). `source="human"`, `created_by=request.user`. Replying to a resolved or dismissed comment is allowed and does not reopen it [ASSUMED]. Another team's comment → 404; billing_admin → 403. Updates the parent comment's `updated_at`.
### UI
In `CommentCard` (US-053): replies listed under the comment, oldest first (author name, relative time, text; AI replies get an "AI" badge). Reply box at the bottom: textarea + "Reply" button (disabled while empty or saving); Ctrl+Enter submits. After success, the `comments` query is invalidated and the box clears. Errors are shown inline and the text is kept.

## Acceptance criteria
1. Given an open comment, when I post a reply, then it appears under the comment with my name.
2. Given empty text, the Reply button is disabled and the API returns 400.
3. Given another team's comment id, the API returns 404.
4. Replies render in chronological order.

## Out of scope
Assistant mentions (US-076); editing replies (US-056); reactions (US-057).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-054-01 | integration | valid reply | 201, `source` "human" |
| TC-054-02 | integration | `text: "  "` / 5001 chars | 400 / 400 |
| TC-054-03 | integration | other team / billing_admin | 404 / 403 |
| TC-054-04 | integration | reply on resolved comment | 201, status stays resolved |
| TC-054-05 | component | type + Ctrl+Enter (MSW 201) | request sent, box cleared |
| TC-054-06 | component | MSW 400 | error shown, text kept |

## Agent hints
1. Backend tests in `comments/tests/test_replies.py`; component test in `features/comments/CommentCard.test.tsx`.
2. Add a `reply` action on the comment viewset; add `ReplyList` and `ReplyBox` components.
- Files: backend/comments/views.py, serializers.py; frontend/src/features/comments/CommentCard.tsx, ReplyBox.tsx, src/api/useComments.ts.
- Verify: `cd backend && uv run pytest comments -q`; `cd frontend && npm run test -- src/features/comments`.

## Dependencies
US-053.

## Context pack
- this story; backend/comments/serializers.py, views.py; frontend/src/features/comments/CommentCard.tsx
