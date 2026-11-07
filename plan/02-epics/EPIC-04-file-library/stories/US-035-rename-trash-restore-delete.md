# US-035 Rename, trash, restore, permanent delete
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — soft delete with a few endpoints.
Size: M

## Story
As a team member, I want to rename files, move them to trash and restore them, so that mistakes are recoverable.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Rename via `PATCH /drawings/{id}/` | P1 §2.9 #4 | OBSERVED (public API) | Medium |
| `GET /api/drawings/trash/`, `POST /api/drawings/restore/ {ids}`, `POST /api/drawings/permanent-delete/ {ids}` | P2 §2.2 | OBSERVED (bundle) | Medium |
| Route `/drawings/trash`; Trash in the left rail | E §1.2; EV screenshot | OBSERVED | High |
| Retention: keep until permanently deleted | OQ-14 | ASSUMED (A-14) | — |

## Detailed requirements
### API
- `PATCH /api/drawings/<id>/ {name}` (1–200 chars) → 200.
- `DELETE /api/drawings/<id>/` → sets `deleted_at=now`, 204.
- `GET /api/drawings/trash/` → paginated trashed files of the current drive scope (same item shape as US-032, plus `deleted_at`).
- `POST /api/drawings/restore/ {"ids":[...]}` → 200 `{"restored": n}`; restores into the original folder, or root if that folder no longer exists.
- `POST /api/drawings/permanent-delete/ {"ids":[...]}` → 200 `{"deleted": n}`; only trashed files; deletes versions, comments, runs and stored files (files removed after DB commit via `transaction.on_commit`). **Admin or the file's creator only** [ASSUMED]; others' ids are skipped and counted in `{"skipped": m}`.
- Trashed files: detail/viewer endpoints return 404; listing excludes them.
- Ids from other teams are ignored (count as skipped) — never 403.
### UI
- Row kebab menu: Rename (inline dialog), Move to… (US-033), Move to trash (confirm).
- `/drawings/trash`: list with checkboxes, "Restore" and "Delete forever" buttons (confirm dialog: "This can't be undone."). Empty state "Trash is empty".

## Acceptance criteria
1. Renaming updates the name in the list.
2. Moving to trash removes the file from the list and shows it in Trash; its viewer URL returns 404.
3. Restore brings it back to its folder.
4. Delete forever removes DB rows and stored files; a member can't permanently delete someone else's file.
5. Ids of another team are skipped.

## Out of scope
Automatic purge (OQ-14); folder trash.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-035-01 | integration | rename "" / 201 chars / valid | 400 / 400 / 200 |
| TC-035-02 | integration | DELETE then GET detail | 204 then 404 |
| TC-035-03 | integration | trash list | contains file with deleted_at |
| TC-035-04 | integration | restore, folder deleted meanwhile | restored to root |
| TC-035-05 | integration | permanent delete by creator | rows + files gone |
| TC-035-06 | integration | permanent delete by other member | skipped |
| TC-035-07 | integration | permanent delete of non-trashed file | skipped |
| TC-035-08 | component | trash page restore (MSW) | list refresh |

## Agent hints
1. Tests in `files/tests/test_trash.py`; component test `features/library/TrashPage.test.tsx`.
2. Add `deleted_at` filtering to the base queryset helper in `files/services.py` so every view excludes trashed files by default.
- Files: files/views.py, files/services.py, files/urls.py, frontend/src/features/library/TrashPage.tsx, FileRowMenu.tsx.
- Avoid: deleting storage files before the DB transaction commits.
- Verify: `cd backend && uv run pytest files -q`.

## Dependencies
US-032.

## Context pack
- this story; backend/files/services.py; plan/01-architecture/data-model.md (Drawing)
