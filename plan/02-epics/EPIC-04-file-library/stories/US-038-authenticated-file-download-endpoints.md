# US-038 Authenticated file download endpoints
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — two read-only views returning files with permission checks.
Size: S

## Story
As a team member, I want to open and download drawing files through the app, so that files are never exposed through public links.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor serves files via signed S3 URLs with 3600 s expiry | EV drawing detail `X-Amz-Expires=3600` | OBSERVED | High |
| Replace signed URLs with authenticated endpoints | DR-07 | ASSUMED (our design) | — |
| Download original PDF / DXF bytes; DXF 404 if uploaded as PDF | P1 §2.9 #8–9 | OBSERVED (OpenAPI) | Medium |
| Viewable file = PDF (original, or converted from DXF) | P1 §2.2 (DXF converted to PDF) | INFERRED | Medium |

## Detailed requirements
### API
`GET /api/versions/{id}/file/` — the viewable PDF.
- Returns `Version.file` with `Content-Type: application/pdf`, `Content-Disposition: inline; filename="<drawing name>.pdf"`.
- If the version is a DXF still converting (`pdf_status` pending/running) → `409` `{"detail": "The PDF is not ready yet."}`. If conversion failed → `409` `{"detail": "The PDF could not be created."}`. If the version has no PDF at all (e.g. a model) → `404`.
`GET /api/versions/{id}/original/` — the original upload.
- Returns `dxf_file` if set, else `step_file` if set, else `file`; `Content-Disposition: attachment; filename="<original filename>"`. Content type by extension (`application/pdf`, `image/vnd.dxf`, `application/step`), fallback `application/octet-stream`.
- Use Django `FileResponse` (streams; no full read into memory).

### Data
No model changes. Add a helper `files/services.py::get_visible_version(user, version_id)` that raises `Http404` when the version's drawing is in a drive the user can't see or is trashed.

### Permissions
Any team member who can see the drive (admin, member). Billing admin → 403. Other team → 404. Unauthenticated → 403.

## Acceptance criteria
1. Given an uploaded PDF version, when a member GETs `/file/`, then 200 with `application/pdf` and identical bytes.
2. Given a PDF version, when GETting `/original/`, then 200 with `attachment` disposition and the original filename.
3. Given a DXF version with `pdf_status=pending`, when GETting `/file/`, then 409.
4. Given a version of another team, when GETting either endpoint, then 404.
5. The drawing payload's `versions[].file` points to `/api/versions/{id}/file/`.

## Out of scope
- Annotated PDF export (US-059); GLB/faces endpoints (US-101); range requests; caching headers beyond Django defaults.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-038-01 | integration | upload sample.pdf, GET /file/ | 200, bytes equal fixture, content-type pdf, inline |
| TC-038-02 | integration | GET /original/ for PDF | 200, attachment; filename="sample.pdf" |
| TC-038-03 | integration | version with pdf_status=pending (factory) | /file/ → 409 "The PDF is not ready yet." |
| TC-038-04 | integration | version with pdf_status=failed | 409 "The PDF could not be created." |
| TC-038-05 | integration | other team's version | 404 on both |
| TC-038-06 | integration | billing_admin | 403 |
| TC-038-07 | integration | trashed drawing's version | 404 |

## Agent hints
1. Write tests in `backend/files/tests/test_download.py`; run, confirm 404s.
2. Add `get_visible_version` to `files/services.py`.
3. Add two function-based or `APIView` views in `files/views.py`; routes in `files/urls.py` under `versions/<uuid:id>/file/` and `versions/<uuid:id>/original/`.
4. Make `VersionSerializer.file` return `reverse("version-file", ...)` as a relative URL.
- Files: `backend/files/views.py`, `urls.py`, `services.py`, `serializers.py`, tests.
- Pattern to copy: retrieve view + permission check in US-030.
- Avoid: `HttpResponse(f.read())` (loads whole file); exposing `MEDIA_URL` publicly (do not add a static media route in production settings).
- Verify: `cd backend && uv run pytest files/tests/test_download.py -q` then `uv run pytest -q && uv run ruff check .`
- Stop and log a question if the frontend can't load a PDF from a same-origin authenticated URL in pdf.js (should work with cookies; report if not).

## Dependencies
- Stories: US-030.
- Data or decisions: none.

## Context pack
- this story file
- plan/01-architecture/architecture.md §3 rule 1
- backend/files/views.py, services.py, serializers.py
