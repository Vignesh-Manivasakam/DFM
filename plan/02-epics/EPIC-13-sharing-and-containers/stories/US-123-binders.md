# US-123 Drawing sheet sets (split multi-sheet PDFs >10 pages)
Epic: EPIC-13 Sharing and containers / Product: A / Status: READY
Suggested model tier: small-ok — PDF page splitting via `pypdf` plus container list/detail views.
Size: M

## Story
As an engineer, I want uploaded PDFs larger than 10 pages to automatically organize into a multi-sheet set (`SheetSet`) with individual sheet files, so that each sheet can be reviewed and signed off separately.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| PDFs with more than 10 pages are split into independent sheets with individual sign-offs; 10 pages or fewer stay one drawing | P1 §2.3 (help page `/en/help/binders/`) | OBSERVED (docs) | Medium |
| ReviewFile fields `binder_id`, `binder_name`, `binder_revision_id`, `sheet_number` | EV drawing detail | OBSERVED (null values) | High for existence |
| Multi-sheet endpoints | P2 §2.9 | OBSERVED (bundle only) | Low |
| Route `/binders/:id`; `binders` query keys in the file list | E §1.2; EV query cache | OBSERVED | Medium |

## Detailed requirements
- **Rule:** When uploading a `.pdf` (`POST /api/files/`) whose `page_count > settings.SHEET_SET_PAGE_THRESHOLD` (default `10`, starting value chosen by us, tunable), create a `SheetSet(id uuid, team FK, drive FK, folder FK nullable, name, original_file FileField, created_by, created_at)` and extract pages `1..N` using `pypdf` into `N` individual 1-page `ReviewFile(kind="drawing", sheet_set=sheet_set, sheet_number=i, name=f"{base} - Sheet {i}")` records (`Version(version_number=1)` each). Response returns `201` with `sheet_set_id` and `sheet_count`.
- **API (`/api/sheet-sets/`):**
  - `GET /api/sheet-sets/` (list), `GET /api/sheet-sets/{id}/` (sheet list with each sheet's `review_status`, `open_comment_count`, `approved_sheets`), `GET /api/sheet-sets/{id}/export/` (combined multi-sheet annotated PDF export).
- **UI:** File list shows a sheet-set row (`"N sheets · A/N approved"`); `/sheet-sets/:id` lists sheets in order and opens each sheet in the standard 2D viewer with a `Prev/Next Sheet` switcher.
- **Permissions:** Same team drive/role rules (`admin`, `member`; `billing_admin` → 403; cross-team → 404).

## Acceptance criteria
1. A 10-page PDF creates 1 normal `ReviewFile` and no `SheetSet`.
2. An 11-page PDF creates 1 `SheetSet` containing 11 single-page sheet `ReviewFile`s (`sheet_number` 1..11).
3. Approving 2 sheets updates the sheet-set detail summary (`approved_sheets == 2`).

## Out of scope for first version
Sheet-set revision sheet-reordering / title-block auto-matching; automated quick-mode batch runs on sheet sets (`US-077`).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-123-01 | integration | upload 10-page PDF | 1 `ReviewFile`, 0 `SheetSet`s |
| TC-123-02 | integration | upload 11-page PDF | 1 `SheetSet` with 11 single-page sheets |
| TC-123-03 | integration | approve 2 sheets -> GET `/api/sheet-sets/{id}/` | `approved_sheets == 2` |
| TC-123-04 | integration | `billing_admin` / other team | 403 / 404 |

## Agent hints
- Files: `backend/files/{models.py,services.py,views.py,urls.py}`, `frontend/src/features/sheet-sets/SheetSetDetailPage.tsx`.
- Verify: `cd backend && uv run pytest files -q`; `cd frontend && npm run test -- src/features/sheet-sets`.

## Dependencies
- Stories: US-030, US-059, US-090.

## Context pack
- this story; `plan/01-architecture/data-model.md`; `US-030`, `US-059`
