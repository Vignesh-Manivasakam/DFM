# US-036 Upload a new version
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — reuses the US-030 upload service.
Size: S

## Story
As an engineer, I want to upload a revised file as a new version, so that review history stays with the drawing.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/drawings/{id}/upload_version/` (multipart `file`) | P2 §2.2 | OBSERVED (bundle) | Medium |
| `version_number` increments; `versions[]` and `latest_version` on detail | EV drawing detail; P3 §2.1 | OBSERVED | High |
| "Version" menu in the viewer header; `V1` badge | EV viewer screenshot | OBSERVED | High |
| New version must be the same kind (drawing vs model) | — | ASSUMED | — |

## Detailed requirements
### API
`POST /api/drawings/<id>/upload_version/` multipart `file` → 201 drawing detail with the new version first in `versions[]` and as `latest_version`.
- Same validation as US-030 (type, size limits from settings). File kind must match: PDF/DXF for `kind=drawing`, STEP for `kind=model`, else 400 `{"detail":"New version must be the same file type family."}`.
- `version_number = max + 1`, computed inside a transaction with `select_for_update` on the drawing to avoid duplicates.
- DXF/STEP trigger the same conversion jobs as first uploads (US-037, US-100).
- Comment carry-over is NOT done here (US-058, blocked).
- Trashed drawing → 404; billing_admin → 403.
### UI
Row menu "Upload new version" and viewer "Version → Upload new version" open a file picker; progress toast; on success the viewer switches to the new version (US-041 adds the switcher).

## Acceptance criteria
1. Given a drawing with V1, when I upload a PDF, then V2 exists and is the latest version.
2. Given a drawing, uploading a STEP file returns 400.
3. Two concurrent uploads produce V2 and V3, never two V2s.
4. The list row shows `V2` after upload.

## Out of scope
Carry-over of comments (US-058); compare (US-124).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-036-01 | integration | upload PDF to V1 drawing | 201, version_number 2 |
| TC-036-02 | integration | STEP to drawing | 400 |
| TC-036-03 | integration | oversize | 400 |
| TC-036-04 | integration | sequential double upload | V2, V3 |
| TC-036-05 | integration | trashed drawing / other team | 404 / 404 |
| TC-036-06 | integration | DXF version | `pdf_status=pending`, job enqueued |

## Agent hints
1. Tests in `files/tests/test_versions.py`.
2. Extract `services.create_version(drawing, file, user)` from US-030 code if not already shared; add the view action.
- Files: files/services.py, files/views.py, files/urls.py, frontend/src/features/library/FileRowMenu.tsx.
- Verify: `cd backend && uv run pytest files -q`.

## Dependencies
US-030.

## Context pack
- this story; backend/files/services.py, views.py
