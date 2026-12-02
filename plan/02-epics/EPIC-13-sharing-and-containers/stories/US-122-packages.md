# US-122 Release packages (3D model + 2D drawings)
Epic: EPIC-13 Sharing and containers / Product: both / Status: READY
Suggested model tier: small-ok — container model plus viewer navigator panel.
Size: M

## Story
As an engineer, I want to group a 3D CAD model and its companion 2D drawings into a release package, so that the team can track combined sign-offs and detect stale drawing links.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/packages/` list item fields: `id, name, folder_id, file_count, approved_files, can_approve, revision_number, draft_count, decision, created_by, updated_at` | EV `authenticated_packages_state.json` | OBSERVED | High |
| File list row shows "1 file · 0/1 approved · 1 draft" with a stack icon | EV `authenticated_team_view.png` | OBSERVED | High |
| ReviewFile has `package_id`, `package_name`, `package_role` | EV drawing detail | OBSERVED (null values only) | Medium |
| Route `/packages/:id` exists | E §1.2 (router paths) | OBSERVED via report, no raw page capture | Low |
| A STEP upload produced a package containing the model | E §1.4 | INFERRED (report narrative) | Low |
| Create, publish, supplier review payloads | P2 §2.10 | Internal contract designed for v1 | — |

## Detailed requirements
- **Data (`files`):** `ReleasePackage(id uuid, team FK, drive FK, folder FK nullable, name, revision_number int default 1, created_by, created_at, updated_at)`; `PackageItem(id uuid, package FK, file FK ReviewFile, role choices primary_model|drawing|supporting, pinned_model_version_id uuid null, position int)`.
- **API (`/api/packages/`):**
  - `GET /api/packages/?drive=&folder=`: lists packages with `file_count`, `approved_files` (items whose `latest_version.review_status == "approve"`), `decision` (`"approve"` if all approved, `"request_changes"` if any requested changes, else `null`), `revision_number`.
  - `POST /api/packages/ {name, file_ids[], drive_id, folder_id?}` → `201`.
  - `GET /api/packages/{id}/`: returns package + ordered items with each file's `latest_version.review_status`, plus `stale_model_warning: bool` when a drawing links `pinned_model_version_id` older than the package `primary_model`'s latest version.
  - `PATCH /api/packages/{id}/ {name?, add_file_ids?, remove_file_ids?, bump_revision?: bool}` → updates items or increments `revision_number`.
- **UI:** Package row badge in file list (`"N files · A/N approved"`); collapsible **Package Navigator** inside the viewer header/left drawer showing each bundled file's review status dot, a stale-model warning banner, and an **"Approve and continue"** button that records `approve` (`POST /api/reviews/`) and opens the next unapproved item.
- **Permissions:** Same team drive/role rules (`admin`, `member`; `billing_admin` → 403; cross-team → 404).

## Acceptance criteria
1. Creating a package with 1 STEP model and 2 PDFs returns `file_count: 3, approved_files: 0`.
2. Approving one drawing updates `approved_files: 1`; approving all sets package `decision: "approve"`.
3. Uploading a new model version triggers `stale_model_warning: true` on drawings pinned to the older model version.
4. Clicking `"Approve and continue"` saves approval for the current version and navigates to the next package item.

## Out of scope for first version
External supplier portals, RFQ quoting, guest links (`D-30`), cross-package assembly BOM extraction.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-122-01 | integration | create package with 1 model + 1 drawing | `file_count=2`, `approved_files=0` |
| TC-122-02 | integration | approve 1 of 2 items, then 2 of 2 | `approved_files=1`, then `2` & `decision="approve"` |
| TC-122-03 | integration | upload new model version | drawing shows `stale_model_warning=true` |
| TC-122-04 | integration | `billing_admin` / other team | 403 / 404 |
| TC-122-05 | component | click `"Approve and continue"` in Package Navigator | posts review and routes to next item |

## Agent hints
- Files: `backend/files/models.py`, `serializers.py`, `views.py`, `urls.py`; `frontend/src/features/packages/PackageNavigator.tsx`, `src/api/usePackages.ts`.
- Verify: `cd backend && uv run pytest files -q`; `cd frontend && npm run test -- src/features/packages`.

## Dependencies
- Stories: US-032, US-090, US-100.

## Context pack
- this story; `plan/01-architecture/data-model.md`; `US-090`
