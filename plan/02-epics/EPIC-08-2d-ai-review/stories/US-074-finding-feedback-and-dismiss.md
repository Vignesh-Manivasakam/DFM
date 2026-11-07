# US-074 Finding feedback (up/down) and dismiss
Epic: EPIC-08 2D AI review / Product: both / Status: READY
Suggested model tier: small-ok — two small actions.
Size: S

## Story
As an engineer, I want to rate AI findings and dismiss false positives, so that the list stays relevant and we can measure AI quality.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Stored field `user_feedback: "up"` on AI comments | EV comments query | OBSERVED | High |
| `POST /api/comments/{id}/feedback/` | P2 §2.8; P3 §1.1 | OBSERVED (path) | Medium |
| Request body: `{vote: 1|-1}` (P2) vs `{vote: "up"}` (P3 diagram) vs `{"feedback": "up"|"down"}` (E, no raw evidence) | — | conflicting; we use `{"feedback": "up"|"down"|null}` (INFERRED from the stored field name) | Low |
| `POST /api/comments/{id}/dismiss_ai/`; status `dismissed`; `ai_dismissed` | P2 §2.8; P1 §2.9; EV | OBSERVED | Medium |

## Detailed requirements
### API
- `POST /api/comments/<id>/feedback/ {"feedback": "up"|"down"|null}` → 200 comment. Only for `source="ai"` comments (else 400). Feedback is per comment, last writer wins [ASSUMED; vendor stores a single value]. `null` clears it.
- `POST /api/comments/<id>/dismiss_ai/` → 200 comment with `status="dismissed"`, `ai_dismissed=true`. Only AI comments (else 400). Reopen (US-055) undoes it.
- Team members who can work on files; other team 404; billing_admin 403.
- Feedback values are exported in the eval harness (US-140 reads `user_feedback` counts per run).
### UI
On AI comment cards: 👍 / 👎 toggle buttons (active state from `user_feedback`), and "Dismiss" (with tooltip "Not an issue"). Dismissed cards move to a "Dismissed" filter in the sidebar; pins grey (US-042).

## Acceptance criteria
1. Clicking 👍 stores `user_feedback="up"`; clicking it again clears it.
2. Feedback on a user comment returns 400.
3. Dismiss sets status dismissed and hides the card from the "Open" filter.
4. Reopen restores the dismissed finding to open.

## Out of scope
Free-text feedback; the "Did I catch what matters?" prompt (shape unknown).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-074-01 | integration | feedback up / null | stored / cleared |
| TC-074-02 | integration | feedback "maybe" | 400 |
| TC-074-03 | integration | feedback on user comment | 400 |
| TC-074-04 | integration | dismiss AI comment | dismissed, ai_dismissed true |
| TC-074-05 | integration | dismiss user comment | 400 |
| TC-074-06 | integration | other team / billing_admin | 404 / 403 |
| TC-074-07 | component | click 👍 (MSW) | active state |

## Agent hints
1. Tests in `comments/tests/test_ai_actions.py`.
2. Add two actions to the comment viewset via `comments/services.py`; add buttons to `CommentCard`.
- Files: backend/comments/services.py, views.py; frontend/src/features/comments/CommentCard.tsx, AiActions.tsx, src/api/useComments.ts.
- Stop if: capture G2 shows a different feedback body — update only the request body mapping and log it in decisions-log.
- Verify: `cd backend && uv run pytest comments -q`.

## Dependencies
US-053, US-072.

## Context pack
- this story; backend/comments/services.py, views.py
