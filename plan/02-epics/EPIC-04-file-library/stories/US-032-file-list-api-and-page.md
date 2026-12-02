# US-032 File list API and page with search, filters, sort, paging
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — standard filtered list + a table page.
Size: M

## Story
As a team member, I want to see, search and filter our files, so that I can find a drawing or model quickly.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/drawings/?sort=last_updated&page=1` returns `{count,next,previous,results}` | EV `authenticated_api_probe.json`, perf entries | OBSERVED | High |
| Filters `search, status, owner, folder, drive, page` | P2 §2.2 | OBSERVED (bundle) | Medium |
| Results mix `type: "draft"` and `type: "drawing"` | EV drawings list | OBSERVED (drafts out of v1) | High |
| UI: search box "Search files...", "All types", "All statuses", breadcrumb "Home", rows with icon, name, version badge `V1`, "Owner: … Updated: … 1 open comment", kebab menu, checkbox | EV `authenticated_team_view.png` | OBSERVED | High |
| Package row "1 file · 0/1 approved · 1 draft" | same | OBSERVED (packages blocked, US-122) | High |

## Detailed requirements
### API `GET /api/drawings/`
Query: `drive` (uuid, or `team`/`personal` shortcuts), `folder` (uuid or `root`), `search` (case-insensitive substring of name), `kind` (`drawing`|`model`), `status` (`open_comments` = has open comments, `reviewed` = latest version has a ReviewDecision, `unreviewed`) [values ASSUMED; vendor "All statuses" options not captured], `sort` (`last_updated` default, `name`, `-name`, `created`), `page` (size 25).
Excludes trashed files. Result item schema (`type` always `"drawing"` in v1; each item includes `id`, `name`, `kind`, `created_by`, `created_at`, `updated_at`, `folder_id`, `folder_name`, and `latest_version` summary):
- Raw capture: `evidence/authenticated_api_probe.json` and `evidence/authenticated_query_cache_dump.json` (`queryKey: ["drawings", {"sort": "last_updated", "page": 1}]`), plus `evidence/authenticated_drawing_detail.json`
- Internal schema: `plan/01-architecture/data-model.md` (`Drawing`, `Version`) and `plan/01-architecture/api-catalogue.md` (`Files and versions` -> `GET /api/drawings/`)
Scoped to the user's team; personal drives only visible to their owner. billing_admin → 403.
### UI `/drawings` (`features/library/FileListPage.tsx`)
- Title = drive name; search input (debounced 300 ms); "All types" select (All, Drawings, 3D models); "All statuses" select (All, Open comments, Reviewed, Not reviewed); sort select; breadcrumb "Home".
- Rows: kind icon (document / cube), name, `V<n>` badge, "Owner: <name> · Updated: <date> · <n> open comments" (omit the count part when 0), kebab menu placeholder (US-035 fills it). Click opens `/drawing/<id>`.
- Paging: "Previous"/"Next" buttons when `previous`/`next` exist.
- States: loading skeleton rows; empty "No files yet. Upload a drawing or STEP model." with the upload button (US-031); empty search "No files match"; error alert with retry.
- Filters are kept in the URL query string.

## Acceptance criteria
1. Given 30 files, page 1 shows 25 and "Next" loads the remaining 5.
2. Given search "brack", only names containing it (any case) are listed.
3. Given kind filter "3D models", only `kind=model` rows appear.
4. A trashed file never appears.
5. Another team's files never appear; a billing_admin gets 403.
6. Empty state shows when there are no files.

## Out of scope
Folders (US-033), drive switching UI (US-034), row actions (US-035).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-032-01 | integration | 30 files, page 1 / 2 | 25 / 5, `next` set / null |
| TC-032-02 | integration | `search=BRACK` | matching only |
| TC-032-03 | integration | `kind=model` | models only |
| TC-032-04 | integration | `status=open_comments` | only files with open comments |
| TC-032-05 | integration | trashed file present | excluded |
| TC-032-06 | integration | other team's file; other user's personal drive | excluded |
| TC-032-07 | integration | billing_admin | 403 |
| TC-032-08 | integration | `sort=name` | alphabetical |
| TC-032-09 | component | MSW empty list | empty state text |
| TC-032-10 | component | type in search | request has `search=` after debounce |

## Agent hints
1. Tests in `files/tests/test_list.py` and `features/library/FileListPage.test.tsx`.
2. Add `DrawingListSerializer`, filter logic in `files/services.py` (`list_files(user, params)`), use `scope_to_team`; page in frontend with `useDrawings(params)`.
- Files: files/serializers.py, files/services.py, files/views.py, frontend/src/api/useDrawings.ts, src/features/library/FileListPage.tsx.
- Avoid: N+1 queries — use `select_related` and annotate comment counts.
- Verify: `cd backend && uv run pytest files -q`; `cd frontend && npm run test -- src/features/library`.

## Dependencies
US-030, US-012.

## Context pack
- this story; plan/01-architecture/data-model.md (Drawing, Version); backend/files/views.py; backend/teams/permissions.py
