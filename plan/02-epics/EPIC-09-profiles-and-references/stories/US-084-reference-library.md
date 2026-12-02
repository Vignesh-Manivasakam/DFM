# US-084 Reference library: upload, list, delete PDFs
Epic: EPIC-09 Profiles and references / Product: both / Status: READY
Suggested model tier: small-ok — file upload CRUD.
Size: S

## Story
As a team admin, I want to upload our company standards as PDFs, so that reviews can later check drawings against them.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Page text: "Reference library — PDFs the assistant can check your drawings against. Shared with everyone on your team."; drop zone "Drop a PDF here to add a reference document — Up to 50 MB each — Browse files"; empty "No reference documents yet." | EV settings Reference library tab text (`evidence/authenticated_settings_all_tabs.json`) | OBSERVED | High |
| `GET /api/reference-documents/` | EV settings network list | OBSERVED (path) | High |
| Profiles link references via `reference_document_ids`; runs store `reference_document_names` | EV profiles, drawing detail | OBSERVED | High |
| Max 200 files | E §1.2 (no raw evidence) | ASSUMED | Low |

## Detailed requirements
### Data
`ReferenceDocument(id, team, name, file, size_bytes, page_count, uploaded_by, created_at)`. Add M2M `ReviewProfile.reference_documents` (US-080 left it out).
### API
- `GET /api/reference-documents/` → `[{"id","name","size_bytes","page_count","uploaded_by":{...},"created_at"}]`.
- `POST /api/reference-documents/` multipart `file` (PDF magic bytes, ≤ `MAX_UPLOAD_MB_REFERENCE` default 50) → 201; name = filename without extension; team limit `MAX_REFERENCE_DOCS` default 200 → 400.
- `DELETE /api/reference-documents/<id>/` → 204; removes it from profiles.
- Profile create/patch (US-080) accepts `reference_document_ids` (must belong to the team).
- Permissions: admin and member; billing_admin 403; other team 404.
### UI
Route `/settings/reference-library`: drop zone with the limits text, list (name, pages, size, uploaded by, date, delete). In the profile editor (US-081), a multi-select "Reference documents".

## Acceptance criteria
1. Uploading a 1 MB PDF lists it with its page count.
2. A 51 MB PDF or a non-PDF returns 400.
3. Deleting removes it from list and from any profile.
4. A profile can reference documents of its own team only.

## Out of scope
Using references in reviews (US-085); text indexing.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-084-01 | integration | upload fixture PDF | 201, page_count |
| TC-084-02 | integration | 51 MB sparse file / txt | 400 / 400 |
| TC-084-03 | integration | delete linked doc | profile ids updated |
| TC-084-04 | integration | profile with other team's doc id | 400 |
| TC-084-05 | integration | billing_admin | 403 |
| TC-084-06 | component | drop file (MSW) | list refresh |

## Agent hints
1. Tests in `profiles/tests/test_references.py`.
- Files: backend/profiles/models.py, serializers.py, views.py, urls.py; frontend/src/features/settings/ReferenceLibraryPage.tsx.
- Pattern: reuse the PDF validation helper from US-030 (`files/services.py`).
- Verify: `cd backend && uv run pytest profiles -q`; migration check.

## Dependencies
US-021, US-013.

## Context pack
- this story; backend/files/services.py (validation); backend/profiles/models.py
