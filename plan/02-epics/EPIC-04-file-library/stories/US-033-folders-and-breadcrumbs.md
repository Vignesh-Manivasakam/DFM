# US-033 Folders and breadcrumbs
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — a self-referencing model and simple CRUD.
Size: M

## Story
As a team member, I want to organise files in folders, so that large projects stay navigable.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Folders exist per drive; query keys `folders/children/root:<drive>`, `folders/detail`, `folders/access`; `folder_id`, `folder_name` on files | EV query cache; EV drawing detail | OBSERVED | High |
| `/api/folders/` endpoint | EV perf entries | OBSERVED (path) | High |
| Breadcrumb "Home" with a new-folder icon | EV `authenticated_team_view.png` | OBSERVED | High |
| Folder fields, delete rules, nesting depth | — | ASSUMED (A-15) | — |

## Detailed requirements
### Data
`Folder(id uuid, drive FK, parent FK self null, name ≤100, created_by, created_at)`. Unique `(drive, parent, name)`. `Drawing.folder` FK nullable, must be in the same drive.
### API
- `GET /api/folders/?drive=<id>&parent=<id|root>` → `[{"id","name","parent_id","drive_id","created_at"}]`.
- `GET /api/folders/<id>/` → folder + `path: [{"id","name"}...]` from root (for breadcrumbs).
- `POST /api/folders/ {name, drive_id, parent_id}` → 201. Duplicate name in the same parent → 400.
- `PATCH /api/folders/<id>/ {name}` → rename.
- `DELETE /api/folders/<id>/` → 204 only if it has no subfolders and no non-trashed files; else 400 `{"detail":"Folder is not empty."}`.
- `PATCH /api/drawings/<id>/ {folder_id}` moves a file (same drive only, else 400).
- All scoped to team; personal drive folders only for the owner; billing_admin → 403.
### UI
- File list shows folders first (folder icon, name), then files. Click a folder → `?folder=<id>`.
- Breadcrumb: Home › Folder › Subfolder, each clickable. New-folder icon next to it opens a name prompt.
- Folder row menu: Rename, Delete (disabled message when not empty).
- File row menu: "Move to…" opens a folder picker for the same drive.

## Acceptance criteria
1. Given I create "Brackets" in Home, then it appears first in the list and opening it shows an empty folder.
2. Breadcrumbs show the full path and navigate back.
3. Deleting a non-empty folder returns 400 and shows the message.
4. Moving a file into a folder removes it from Home and shows it inside.
5. Folders of another team or another user's personal drive return 404.

## Out of scope
Folder sharing/access lists (EPIC-13); drag-and-drop moves.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-033-01 | integration | create, list root | folder present |
| TC-033-02 | integration | duplicate name same parent | 400 |
| TC-033-03 | integration | detail path for depth 3 | 3-item path |
| TC-033-04 | integration | delete with file / with subfolder / empty | 400 / 400 / 204 |
| TC-033-05 | integration | move file to folder in other drive | 400 |
| TC-033-06 | integration | other team folder | 404 |
| TC-033-07 | integration | list drawings `folder=<id>` and `folder=root` | correct sets |
| TC-033-08 | component | breadcrumb click | URL updated |

## Agent hints
1. Tests in `files/tests/test_folders.py`; component test `features/library/Breadcrumbs.test.tsx`.
2. Add Folder model (in `files` app), viewset, `folder` filter in `list_files`; UI pieces.
- Files: files/models.py, files/views.py, files/serializers.py, frontend/src/features/library/Breadcrumbs.tsx, FileListPage.tsx.
- Verify: `cd backend && uv run pytest files -q`; migration check.

## Dependencies
US-032.

## Context pack
- this story; plan/01-architecture/data-model.md (Folder); backend/files/services.py
