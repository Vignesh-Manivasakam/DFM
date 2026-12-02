# US-030 ReviewFile and version models, PDF upload API
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — standard Django model + DRF view with a clear payload example.
Size: M

## Story
As a team member, I want to upload a PDF drawing into a drive, so that it is stored as a file with version 1 and can be reviewed.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/files/` multipart `name`, `file` → 201 with drawing + versions | P3 §2.1 | OBSERVED | High |
| ReviewFile fields `id, name, kind, share_token, link_sharing_enabled, created_by, created_at, updated_at, folder_id, folder_name, location.drive` | EV `authenticated_drawing_detail.json` | OBSERVED | High |
| Version fields `id, version_number, file, dxf_file, step_file, glb_file, glb_status, glb_error, pdf_status, pdf_error, uploaded_by, uploaded_at, page_count, comment_count, open_comment_count, has_successful_ai_review` | EV drawing detail | OBSERVED | High |
| `latest_version` on the drawing payload | EV drawing detail | OBSERVED | High |
| Optional `drive_id`, `folder_id` on upload | P2 §2.2 | OBSERVED (bundle) | Medium |
| PDF max 20 MB | P1 §2.3; OQ-15 | OBSERVED (bundle) | Medium |
| `file` is a URL to an authenticated endpoint, not a signed S3 URL | DR-07 | ASSUMED | — |
| Default drive is the user's team drive | I from EV drives list (team drive listed first, `location.drive.kind: "team"` on uploaded file) | INFERRED | Medium |

Reference capture & internal schema (captured vendor JSON omitted):
- Raw capture: `evidence/authenticated_drawing_detail.json` (and `evidence/authenticated_query_cache_dump.json`, `queryKey: ["drawing", ...]`) for drawing/version and `location.drive` fields
- Internal schema: `plan/01-architecture/data-model.md` (`ReviewFile`, `Version`), `plan/01-architecture/api-catalogue.md` (`Files and versions`), and `Payload (ReviewFileSerializer)` below

## Detailed requirements
### API
`POST /api/files/` (multipart)
- Fields: `file` (required), `name` (optional; default = filename without extension), `drive_id` (optional; default = requester's team drive), `folder_id` (optional; must belong to the drive).
- Accept only `.pdf` in this story (DXF in US-037, STEP in US-100). Check extension (case-insensitive) **and** that the content starts with `%PDF-`.
- Size > `MAX_UPLOAD_MB_PDF` (default 20) → `413` `{"detail": "File is larger than 20 MB."}`.
- Wrong type → `400` `{"detail": "Unsupported file type. Upload a PDF."}`.
- Unreadable PDF (pypdfium2 fails to open) → `400` `{"detail": "The PDF could not be read."}`.
- Success → `201` with the drawing payload (below). `page_count` is counted synchronously with pypdfium2.

`GET /api/files/{id}/` → `200` with the same payload.

Payload (ReviewFileSerializer):
```json
{"id":"uuid","name":"str","kind":"drawing","share_token":"uuid","link_sharing_enabled":false,
 "created_by":{"id":1,"email":"...","first_name":"...","last_name":"..."},
 "created_at":"iso","updated_at":"iso","folder_id":null,"folder_name":null,
 "location":{"drive":{"id":"uuid","kind":"team","name":"..."}},
 "versions":[VERSION...],"latest_version":VERSION}
```
VERSION: `id, version_number, file, dxf_file, step_file, glb_file, glb_status, glb_error, pdf_status, pdf_error, uploaded_by, uploaded_at, page_count, comment_count, open_comment_count, has_successful_ai_review`. In this story `file` = `/api/versions/{id}/file/` (endpoint built in US-038), `comment_count`/`open_comment_count` = 0 and `has_successful_ai_review` = false (computed later by US-050 / US-060; leave a single method on the serializer to extend).

### Data
`files/models.py`:
- `ReviewFile`: `id` UUID, `name` (max 255), `kind` choices `drawing|model` default `drawing`, `drive` FK `teams.Drive`, `created_by` FK User, `created_at`, `updated_at`, `share_token` UUID default uuid4, `link_sharing_enabled` bool default False, `deleted_at` datetime null.
- `Version`: `id` UUID, `review_file` FK (related_name `versions`), `version_number` int, `file` FileField nullable, `dxf_file`, `step_file`, `glb_file` FileFields nullable, `pdf_status`/`glb_status` char nullable (choices pending/running/completed/failed from `core/constants.py`), `pdf_error`/`glb_error` text default "", `uploaded_by` FK, `uploaded_at`, `page_count` int default 0. Unique together (`review_file`, `version_number`).
- No `folder` field yet: US-033 adds the FK with its own migration. Until then the serializer returns `folder_id: null`, `folder_name: null`, and a `folder_id` sent on upload is ignored.
- Storage path: `files/<file_id>/v<n>/<original filename>`.

### Permissions
- Authenticated, role with `can_work_on_files` (admin, member). `billing_admin` → 403 [OBSERVED team page: billing admin cannot work on files].
- `drive_id` must be the requester's team drive or their own personal drive; otherwise 404.
- `GET` on a drawing in a drive the user can't see → 404. ReviewFiles with `deleted_at` set → 404 on this endpoint.

## Acceptance criteria
1. Given a member, when they POST a valid 1-page PDF without `name`, then they get 201, `name` equals the filename without extension, `kind` is `drawing`, one version with `version_number` 1 and `page_count` 1.
2. Given no `drive_id`, when uploading, then `location.drive.kind` is `team`.
3. Given a `.txt` renamed to `.pdf`, when uploading, then 400 with the unsupported-type message and nothing is stored.
4. Given a 21 MB PDF and the default limit, when uploading, then 413.
5. Given a billing admin, when uploading, then 403.
6. Given a drawing of team X, when a user of team Y GETs it, then 404.

## Out of scope
- DXF, STEP, ZIP uploads; folders (US-033); list endpoint (US-032); file download (US-038); UI (US-031).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-030-01 | integration | POST `tests/fixtures/sample.pdf` as member | 201; name `sample`; versions[0].version_number 1; page_count 1 |
| TC-030-02 | integration | POST `sample-3page.pdf` | page_count 3 |
| TC-030-03 | integration | POST text file named `x.pdf` | 400, detail "Unsupported file type. Upload a PDF." |
| TC-030-04 | integration | settings `MAX_UPLOAD_MB_PDF=1`, POST 2 MB PDF | 413 |
| TC-030-05 | integration | POST as billing_admin | 403 |
| TC-030-06 | integration | GET drawing of another team | 404 |
| TC-030-07 | integration | POST with `drive_id` of own personal drive | 201, location.drive.kind `personal` |
| TC-030-08 | integration | POST with `drive_id` of another user's personal drive | 404 |
| TC-030-09 | unit | serializer output keys | exactly the keys listed in Payload |
| TC-030-10 | integration | unauthenticated POST | 403 (DRF session auth default) |

## Agent hints
1. Write TC-030-01..10 in `backend/files/tests/test_upload.py` using `APIClient`, factories from `teams` (US-020) and the fixtures folder. Run; they fail (404 route).
2. Create the `files` app; add models and a migration (`uv run python manage.py makemigrations files`).
3. Put validation + creation in `files/services.py::create_file_from_upload(user, uploaded_file, name, drive_id)`; count pages with `pypdfium2.PdfDocument(path)`.
4. `files/serializers.py`: `VersionSerializer`, `ReviewFileSerializer` (nested `versions`, `latest_version`, `location`).
5. `files/views.py`: a `ReviewFileViewSet` with `create` and `retrieve` only; register in `files/urls.py`; include under `/api/` in `config/urls.py`.
- Files: `backend/files/models.py`, `services.py`, `serializers.py`, `views.py`, `urls.py` (+ migration, tests, `tests/fixtures/sample.pdf`, `sample-3page.pdf` if missing).
- Pattern to copy: the `accounts` app from US-010; team scoping helpers from `teams/permissions.py` (US-021).
- Avoid: trusting the browser MIME type; returning S3-style URLs; computing comment counts here; adding list/update/delete actions.
- Verify:
  - `cd backend && uv run pytest files/tests/test_upload.py -q`
  - `cd backend && uv run pytest -q && uv run ruff check . && uv run python manage.py makemigrations --check --dry-run`
- Stop and log a question if `teams.Drive` or the permissions module doesn't exist yet (dependency not done).

## Dependencies
- Stories: US-020 (drives, memberships), US-021 if available for permissions (else implement `can_work_on_files` check via membership role only).
- Data or decisions: OQ-15 (limits, provisional default).

## Context pack
- this story file
- plan/01-architecture/data-model.md (ReviewFile, Version)
- plan/01-architecture/api-catalogue.md (Files and versions)
- plan/01-architecture/architecture.md §4.1, §6
- backend/accounts/ (pattern), backend/teams/models.py
