# US-120 Share personal-drive files with teammates
Epic: EPIC-13 Sharing and containers / Product: both / Status: READY (D-30)
Suggested model tier: small-ok — team-scoped access list CRUD.
Size: M

## Story
As a file owner, I want to share a personal-drive file with specific teammates as either a commenter or editor, so that colleagues can review draft work without exposing it to the whole team drive.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| ReviewFile has `access_list` (1 entry, the owner) and `past_reviewers` | EV `authenticated_drawing_detail.json` | OBSERVED (field names only) | High for existence, Unknown for shape |
| Per-user role on a file: `my_role: "owner"` | EV drawings list (draft row), E §2.5 | OBSERVED | Medium |
| Drives expose `role`, `external`, `externals` | EV query cache `drives` | OBSERVED | Medium |
| "Shared" entry in the left rail; `shared_with_me` lists | EV screenshot `authenticated_team_view.png`; EV perf entries `/api/files/shared_with_me/` | OBSERVED (empty lists only) | Medium |
| No external guests in v1 (`employees only`) | `D-30` (`OQ-08`) | FINAL (PO) | High |

## Detailed requirements
- **Data (`files`):** `FileAccess(id uuid, file FK ReviewFile, user FK User, role choices commenter|editor, granted_by FK User, created_at)`. Unique together `(file, user)`.
- **Permissions (`teams/permissions.py`):** A file in a `personal` drive is readable by its `drive.owner` and any user in `FileAccess` (must belong to the **same** `Team` per `D-30` & `architecture.md` §3 rule 5). Cross-team requests always return `404`. `commenter` may read/comment/reply/tick/review; `editor` adds upload revision & rename.
- **API:**
  - `POST /api/files/{id}/access/ {email, role}` → `201 FileAccess`; non-team email or `billing_admin` target → `400 {"detail": "User is not an eligible member of your team."}`. Only file `created_by` / team `admin` may manage access (`403` otherwise).
  - `DELETE /api/files/{id}/access/{access_id}/` → `204`.
  - `GET /api/files/shared-with-me/` → paginated list of files shared with `request.user`.
- **UI:** Viewer header `"Share"` button opens teammate picker dialog (`commenter` | `editor`); left-rail `/shared` page renders the shared-with-me file list.

## Acceptance criteria
1. Owner of a personal-drive file grants `commenter` access to teammate B → B sees it in `/api/files/shared-with-me/` and can post a comment, but gets `403` on rename.
2. Adding an email outside the team returns 400.
3. Revoking access immediately makes `GET /api/files/{id}/` return 404 for teammate B.

## Out of scope for first version
External guests, public/token share links (`US-121` `D-30`), folder-level recursive sharing.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-120-01 | integration | owner shares personal file (`commenter`) | teammate reads & comments (201), rename returns 403 |
| TC-120-02 | integration | grant `editor` access -> upload revision | 201 |
| TC-120-03 | integration | email from another team | 400 |
| TC-120-04 | integration | revoke access then teammate GETs file | 404 |
| TC-120-05 | component | `/shared` page renders shared list | displays shared rows + role badge |

## Agent hints
- Files: `backend/files/{models.py,views.py,serializers.py}`, `backend/teams/permissions.py`, `frontend/src/features/files/{ShareDialog.tsx,SharedPage.tsx}`.
- Verify: `cd backend && uv run pytest files teams -q`; `cd frontend && npm run test -- src/features/files`.

## Dependencies
- Stories: US-032, US-023.
- Decision: D-30.

## Context pack
- this story; `plan/04-open-questions/decisions-log.md` (`D-30`); `plan/01-architecture/architecture.md` §3
