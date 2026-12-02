# US-093 Checklist on a version with ticks
Epic: EPIC-10 Review and checklists / Product: both / Status: READY
Suggested model tier: small-ok — attach/detach plus tick toggles.
Size: M

## Story
As a reviewer, I want to attach a checklist to a version and tick items as I check them, so that the team sees what has been verified.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET/PUT/DELETE /api/versions/{id}/checklist/ {checklist_id}`; `POST /api/versions/{id}/checklist/ticks/ {item_id, state}` | P2 §2.11; EV query keys `version-checklist`, `stagedChecklist` | OBSERVED (paths) | Medium |
| Comment field `checklist_item` (string) | EV comments query | OBSERVED (field; link unknown) | Low |
| Ticks per item record who and when | — | ASSUMED | — |

## Detailed requirements
### Data
`VersionChecklist(version OneToOne, checklist FK, attached_by, attached_at)`; `ChecklistItemState(version, item, state: "checked"|"unchecked"|"not_applicable", user, updated_at)`, unique `(version, item)`.
### API
- `GET /api/versions/<id>/checklist/` → `{"checklist": {"id","name","items":[{"id","text","position","state":"checked"|"unchecked"|"not_applicable","updated_by":{"first_name","last_name"}|null,"updated_at"}]}}` or `{"checklist": null}`.
- `PUT /api/versions/<id>/checklist/ {checklist_id}` → 200 same shape; the checklist's `file_kind` must match the version's kind (drawing → `drawing`, model → `cad`) else 400. Replacing a checklist deletes previous states.
- `DELETE /api/versions/<id>/checklist/` → 204.
- `POST /api/versions/<id>/checklist-items/ {item_id, state: "checked"|"unchecked"|"not_applicable"}` → 200 item state (default `unchecked` before interaction); invalid state → 400; item must belong to the attached checklist (400 otherwise); no checklist attached → 400.
- Admin and member; billing_admin 403; other team 404.
### UI
Viewer side panel tab "Checklist" (next to Comments): if none, a select "Attach checklist" (team checklists of the right kind) + Attach; otherwise items with tri-state toggle (`checked`, `unchecked`, `not_applicable` / "N/A"), "updated by X on date" tooltip, progress `"3 / 4 checked"` (with N/A count shown separately when >0, e.g. `"(1 N/A)"`), menu "Change checklist" (confirm: "Ticks will be cleared") and "Remove".

## Acceptance criteria
1. Attaching a 5-item checklist shows 5 `unchecked` items and "0 / 5 checked".
2. Marking an item `checked` or `not_applicable` stores my name and time; resetting to `unchecked` clears `updated_by`.
3. A cad checklist can't be attached to a drawing version (400).
4. Replacing the checklist clears item states.
5. An item marked `not_applicable` displays an N/A badge and does not count as incomplete in applicable progress.

## Out of scope
Linking comments to checklist items; requiring all ticks before approval.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-093-01 | integration | PUT attach, GET | items unchecked |
| TC-093-02 | integration | set state `checked` / `unchecked` | `updated_by` set / null |
| TC-093-03 | integration | wrong file_kind | 400 |
| TC-093-04 | integration | foreign item / no checklist / bad state string | 400 / 400 / 400 |
| TC-093-05 | integration | replace checklist | item states deleted |
| TC-093-06 | integration | other team / billing_admin | 404 / 403 |
| TC-093-07 | component | toggle checkbox (MSW) | progress updates |
| TC-093-08 | integration / component | mark item `not_applicable` | persists `not_applicable`, sets `updated_by`, progress excludes N/A from incomplete total |

## Agent hints
1. Tests in `reviews/tests/test_version_checklist.py`.
- Files: backend/reviews/models.py, views.py, urls.py, serializers.py; frontend/src/features/review/ChecklistPanel.tsx.
- Verify: `cd backend && uv run pytest reviews -q`; `cd frontend && npm run test -- src/features/review`.

## Dependencies
US-092, US-040.

## Context pack
- this story; backend/reviews/models.py; frontend/src/features/comments/CommentsSidebar.tsx (panel pattern)
