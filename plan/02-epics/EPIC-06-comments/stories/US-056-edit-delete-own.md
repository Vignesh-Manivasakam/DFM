# US-056 Edit and delete own comments and replies
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — owner-only update and delete.
Size: S

## Story
As a reviewer, I want to fix or remove my own comments and replies, so that mistakes don't confuse others.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `PATCH /api/comments/{id}/ {text}`, `DELETE /api/comments/{id}/` | P2 §2.8 | OBSERVED (bundle) | Medium |
| `PATCH`/`DELETE /api/replies/{id}/` | api-catalogue | ASSUMED | — |
| Only the author may edit or delete; AI items can't be edited | — | ASSUMED (A-08) | — |

## Detailed requirements
### API
- `PATCH /api/comments/<id>/ {"text"}` (1–5000 chars) → 200 comment. Only `text` is editable; other fields ignored.
- `DELETE /api/comments/<id>/` → 204; deletes replies and reactions with it.
- `PATCH /api/replies/<id>/ {"text"}` → 200 reply; `DELETE /api/replies/<id>/` → 204.
- Allowed only when `created_by == request.user` → else 403 `{"detail":"You can only change your own comments."}`. AI comments and AI replies (`created_by` null) → 403 for everyone (admins dismiss AI findings instead, US-074) [ASSUMED].
- Team admins may delete (not edit) any human comment or reply [ASSUMED, moderation].
- Other team → 404; billing_admin → 403.
### UI
Card and reply "⋯" menu: "Edit" (inline textarea with Save/Cancel) and "Delete" (confirm dialog), only shown when allowed (`created_by.id === me.id`, or Delete for admins). Edited items show "(edited)" when `updated_at` differs from `created_at` by more than 1 s.

## Acceptance criteria
1. The author edits a comment; the new text shows with "(edited)".
2. Another member gets 403 on PATCH and DELETE, and sees no menu items.
3. An admin can delete another member's comment but not edit it.
4. AI comments can't be edited or deleted by anyone.
5. Deleting a comment removes its pin and replies.

## Out of scope
Edit history; undo.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-056-01 | integration | author PATCH / DELETE comment | 200 / 204 |
| TC-056-02 | integration | other member PATCH / DELETE | 403 / 403 |
| TC-056-03 | integration | admin PATCH / DELETE others' comment | 403 / 204 |
| TC-056-04 | integration | PATCH AI comment as admin | 403 |
| TC-056-05 | integration | reply PATCH / DELETE by author | 200 / 204 |
| TC-056-06 | integration | other team | 404 |
| TC-056-07 | component | non-author view | no Edit item |

## Agent hints
1. Tests in `comments/tests/test_edit_delete.py`.
2. Add an object-permission class `IsAuthorOrAdminDelete` in `teams/permissions.py` (the only permissions module) and a `ReplyViewSet` (update, destroy only).
- Files: teams/permissions.py, backend/comments/views.py, urls.py; frontend/src/features/comments/CommentCard.tsx, ItemMenu.tsx.
- Verify: `cd backend && uv run pytest comments teams -q`.

## Dependencies
US-053.

## Context pack
- this story; backend/teams/permissions.py; backend/comments/views.py
