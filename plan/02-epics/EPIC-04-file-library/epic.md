# EPIC-04 File library
Product: both (A drawings, B models share the same library)

## Goal
Users can upload drawings (PDF, DXF) into their team or personal drive, see them in a searchable, filterable list, organise them in folders, upload new versions, trash and restore files, and download them through authenticated endpoints.

## Scope
**In:** `ReviewFile` and `Version` models; PDF upload; DXF upload with background conversion to PDF; the file list (search, type filter, status filter, sort, paging); folders and breadcrumbs; team vs personal drive switching; rename, trash, restore, permanent delete; new versions; authenticated downloads.
**Out:** STEP upload (EPIC-11, US-100); sharing and access lists (EPIC-13); packages and binders (EPIC-13); presigned direct upload (DR-07); ZIP upload until data is captured (US-039, BLOCKED-BY-DATA); the "Shared" left-rail item shows an empty placeholder until US-120.

## Stories in build order
| # | ID | Title | Status | Size |
|---|---|---|---|---|
| 1 | US-030 | ReviewFile and version models, PDF upload API | READY | M |
| 2 | US-038 | Authenticated file download endpoints | READY | S |
| 3 | US-031 | Upload dropzone with type and size validation | READY | S |
| 4 | US-032 | File list API and page with search, filters, sort, paging | READY | M |
| 5 | US-034 | Drive switching (Team / My drive) | READY | S |
| 6 | US-033 | Folders and breadcrumbs | READY | M |
| 7 | US-035 | Rename, trash, restore, permanent delete | READY | M |
| 8 | US-036 | Upload a new version | READY | S |
| 9 | US-037 | DXF upload with background conversion to PDF | READY | M |
| 10 | US-039 | ZIP bulk upload | BLOCKED-BY-DATA (G4) | M |

## Runnable milestone
After US-032: log in, upload a PDF from the library page, and see it listed with owner, updated date, version badge and comment count.

## Exit criteria
1. All READY stories are DONE and their tests pass.
2. E2E `frontend/e2e/library.spec.ts` covers: upload PDF → appears in list → rename → trash → restore → permanent delete.
3. A file in another team's drive is never listed and returns 404 on direct access.
4. Every upload limit is a setting (`MAX_UPLOAD_MB_PDF=20`, `MAX_UPLOAD_MB_DXF=5`) [OQ-15].
5. Parity checks in `plan/03-testing/parity-checklist.md` for the file list have been run by the product owner.
