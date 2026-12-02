# US-092 Checklist templates and settings page
Epic: EPIC-10 Review and checklists / Product: both / Status: READY
Suggested model tier: small-ok — parent/child CRUD and a list page.
Size: M

## Story
As a team admin, I want to define checklists that reviewers tick off, so that human reviews cover the same points every time.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Page text: "Checklists — Lists your reviewers tick off on a version. Pick one when you ask for a review."; tabs "Drawings (0) | 3D CAD (0)"; empty "No checklists yet. A checklist lists what reviewers tick off, e.g. "Overall dimensions given"."; "New checklist" | EV settings Checklists tab text; screenshot `authenticated_settings_checklists_tab.png` | OBSERVED | High |
| `GET/POST /api/checklists/`, `PUT/DELETE /api/checklists/{id}/` | P2 §2.11; EV network | OBSERVED (paths) | Medium |
| Payload `{name, rules: [...], standard: "ISO"|"ASME"}` | P2 §2.11 | OBSERVED (bundle, doubtful) | Low |
| Fields name, file_kind, items[text, position] | data-model.md | ASSUMED | — |

## Detailed requirements
### Data (app `reviews`)
`Checklist(id, team, name ≤100, file_kind drawing|cad, created_by, created_at, updated_at)`; `ChecklistItem(id, checklist, text ≤300, position)`. 1–50 items per checklist [ASSUMED].
### API
- `GET /api/checklists/?file_kind=` → `[{"id","name","file_kind","items":[{"id","text","position"}],"updated_at"}]`.
- `POST /api/checklists/ {name, file_kind, items:[{"text"}...]}` → 201.
- `PUT /api/checklists/<id>/ {name, items:[{"id"?,"text"}...]}` → 200; items without id are created, missing ids deleted, order = list order. Deleting an item keeps old ticks via `ChecklistItemState.item` set null? — Simpler: ticks reference items with `on_delete=CASCADE` [ASSUMED; history loss accepted in v1].
- `DELETE /api/checklists/<id>/` → 204; detaches it from versions.
- We do not implement `standard` (doubtful field) [ASSUMED].
- Admin and member may edit; billing_admin 403; other team 404.
### UI
Route `/settings/checklists`: our header text, tabs Drawings / 3D CAD with counts, cards (name, item count, items preview), "New checklist" editor (name, item rows with add/remove/move up/down), Edit/Delete menu. Empty state with an example.

## Acceptance criteria
1. Creating a drawing checklist with 3 items lists it in the Drawings tab.
2. PUT with reordered and one removed item stores the new order and deletes the removed item.
3. A checklist with 0 items or 51 items → 400.
4. billing_admin → 403.

## Out of scope
Attaching to versions (US-093); review requests (US-091).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-092-01 | integration | create with 3 items | 201, positions 0..2 |
| TC-092-02 | integration | PUT reorder + remove | stored order, item deleted |
| TC-092-03 | integration | 0 / 51 items | 400 / 400 |
| TC-092-04 | integration | other team / billing_admin | 404 / 403 |
| TC-092-05 | component | empty tab | empty text with example |
| TC-092-06 | component | editor add/remove rows, save (MSW) | correct PUT body |

## Agent hints
1. Tests in `reviews/tests/test_checklists.py`.
- Files: backend/reviews/models.py, serializers.py, views.py, urls.py; frontend/src/features/settings/ChecklistsPage.tsx.
- Verify: `cd backend && uv run pytest reviews -q`; migration check.

## Dependencies
US-021, US-013.

## Context pack
- this story; backend/reviews/models.py; frontend/src/features/settings/ReviewProfilesPage.tsx (pattern)
