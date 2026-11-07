# US-055 Resolve and reopen comments
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — two state transitions.
Size: S

## Story
As a reviewer, I want to mark comments resolved and reopen them, so that the open-issue count reflects reality.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/comments/{id}/resolve/` → `{"id","status":"resolved","updated_at"}` | P3 §2.5 | OBSERVED | High |
| `POST /api/comments/{id}/reopen/` | P2 §2.8 | OBSERVED (bundle) | Medium |
| Status enum `open | resolved | dismissed` | P1 §2.9 | OBSERVED | High |
| `open_comment_count` on version; list row "1 open comment" | EV drawing detail; EV list screenshot | OBSERVED | High |
| `resolved_in_version_number` field | EV comment object | OBSERVED (semantics blocked, US-058) | Low |

## Detailed requirements
### API
- `resolve/`: `open → resolved`; returns the full comment object (superset of the observed response). Already resolved → 200, unchanged (idempotent). Dismissed → 400 `{"detail":"Dismissed findings can't be resolved."}` [ASSUMED].
- `reopen/`: `resolved | dismissed → open` (for dismissed AI findings also sets `ai_dismissed=false`) [ASSUMED]; already open → 200 unchanged.
- Any team member who can work on files may resolve or reopen any comment of the team [ASSUMED; vendor permission unknown]. Other team → 404; billing_admin → 403.
- `open_comment_count` reflects the change (computed, no stored counter).
### UI
Card header: "Resolve" (check icon) when open; "Reopen" when resolved or dismissed. Resolved cards collapse to one line in the sidebar's "All" filter and appear under a "Resolved" filter (US-053 filter). Overlay pin turns grey (US-042). The header comment-count button (US-041) updates.

## Acceptance criteria
1. Resolving an open comment sets status resolved, the pin turns grey and the open count drops by one.
2. Reopening sets status open.
3. Resolving a dismissed comment returns 400.
4. Repeating resolve returns 200 with no change.
5. Billing admin → 403; other team → 404.

## Out of scope
Dismissing AI findings (US-074); resolution on version upload (US-058).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-055-01 | integration | resolve open | 200, resolved |
| TC-055-02 | integration | resolve twice | 200, unchanged |
| TC-055-03 | integration | reopen resolved / dismissed | open, `ai_dismissed` false |
| TC-055-04 | integration | resolve dismissed | 400 |
| TC-055-05 | integration | other team / billing_admin | 404 / 403 |
| TC-055-06 | integration | version `open_comment_count` before/after | 2 → 1 |
| TC-055-07 | component | click Resolve (MSW) | comments refetched, button shows Reopen |

## Agent hints
1. Tests in `comments/tests/test_status.py`; component test in `CommentCard.test.tsx`.
2. Put transitions in `comments/services.py` (`resolve(comment)`, `reopen(comment)`), call from viewset actions.
- Files: backend/comments/services.py, views.py; frontend/src/features/comments/CommentCard.tsx, src/api/useComments.ts.
- Verify: `cd backend && uv run pytest comments -q`; `cd frontend && npm run test -- src/features/comments`.

## Dependencies
US-053.

## Context pack
- this story; backend/comments/views.py; plan/01-architecture/data-model.md (Comment)
