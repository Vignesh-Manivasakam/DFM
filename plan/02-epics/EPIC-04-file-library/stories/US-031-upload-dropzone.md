# US-031 Upload dropzone with type and size validation
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — one component plus a mutation hook, rules fully listed.
Size: S

## Story
As a team member, I want to drop or pick a drawing file in the library, so that I can upload it without leaving the page.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Upload entry point on the files page | P1 §2.1 (`/en/upload/` dropzone validation); E §4.1 route `/drawings/new` | OBSERVED (existence) | Medium |
| Client-side size check by extension: DXF 5 MB, STEP 500 MB, else 20 MB | P1 §2.3 `getMaxSize` | OBSERVED (bundle) | Medium |
| Accepted types PDF, DXF (STEP enabled by US-100) | P1 §2.2 | OBSERVED (docs) | Medium |
| Unsupported formats rejected (DWG, TIFF, native CAD, STL...) | P1 §2.2 FAQ | OBSERVED | Medium |
| Dropzone text, progress UI, toasts | none | ASSUMED | — |

## Detailed requirements
### UI
- Component `frontend/src/features/library/UploadDropzone.tsx`, shown at the top of the file list page area (US-032 places it; in this story render it on the existing library route or a placeholder `/drawings` page).
- Text: "Drop a PDF or DXF file here, or click to browse" and hint "PDF up to 20 MB · DXF up to 5 MB" (limits from `GET /api/health/`? **No** — hard-code in `features/library/limits.ts` mirroring backend defaults; backend remains the authority) [ASSUMED].
- Accept attribute: `.pdf,.dxf`. One file at a time in v1 [ASSUMED].
- States: idle; dragging-over (highlighted border); uploading (progress bar using `XMLHttpRequest` upload progress or indeterminate bar); success (toast "Uploaded <name>", list refetched); error (inline message with the server `detail` text).
- Client checks before upload: extension in allowed list else "Unsupported file type. Upload a PDF or DXF."; size over limit else "File is larger than N MB." No request is sent when a client check fails.
- Upload goes to `POST /api/drawings/` as multipart with `file`, plus `drive_id`/`folder_id` from current library context when available (props).
- On success invalidate the `['drawings']` query.

### API
Uses `POST /api/drawings/` from US-030 (and DXF from US-037 once done; until then the server answers 400 for DXF, which is shown as the error).

### Permissions
Hidden for billing admins (`me.role === "billing_admin"`) [INFERRED from team page permissions].

## Acceptance criteria
1. Given a 1 MB PDF, when the user drops it, then a POST is sent and on 201 a success toast shows and the list refetches.
2. Given a `.dwg` file, when dropped, then the unsupported-type message shows and no request is sent.
3. Given a 25 MB PDF, when picked, then "File is larger than 20 MB." shows and no request is sent.
4. Given the server returns 400 `{"detail":"The PDF could not be read."}`, then that text shows in the error state.
5. While uploading, the dropzone shows progress and ignores new drops.

## Out of scope
- Multiple files, ZIP (US-039), STEP (US-100), new version upload (US-036), naming dialog.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-031-01 | component | drop `a.pdf` (1 KB), MSW returns 201 | success toast; `drawings` query invalidated |
| TC-031-02 | component | drop `a.dwg` | message shown; MSW handler not called |
| TC-031-03 | component | file object size 25 MB `.pdf` | size message; no call |
| TC-031-04 | component | MSW 400 with detail | detail text shown |
| TC-031-05 | component | `.DXF` uppercase, 1 MB | request sent (case-insensitive) |
| TC-031-06 | unit | `limits.ts` `maxBytesFor("x.dxf")` | 5×1024×1024 |
| TC-031-07 | component | me.role billing_admin | dropzone not rendered |

## Agent hints
1. Write tests in `UploadDropzone.test.tsx` with MSW handlers in `src/test/handlers.ts`.
2. Create `features/library/limits.ts` (allowed extensions + `maxBytesFor`).
3. Create `src/api/useUploadDrawing.ts` (TanStack `useMutation`, FormData, CSRF header via `client.ts`).
4. Create the component with Mantine `Dropzone` (`@mantine/dropzone`) and `notifications`.
- Files: `UploadDropzone.tsx`, `UploadDropzone.test.tsx`, `limits.ts`, `src/api/useUploadDrawing.ts`, `src/features/library/strings.ts`.
- Pattern to copy: API client and hooks from US-011.
- Avoid: setting `Content-Type` manually for FormData (the browser sets the boundary); duplicating server validation logic beyond extension and size.
- Verify: `cd frontend && npm run test -- src/features/library/UploadDropzone.test.tsx && npm run lint && npm run typecheck`
- Stop and log a question if `@mantine/dropzone` is not allowed by the organisation's package policy.

## Dependencies
- Stories: US-030, US-012.
- Data or decisions: OQ-15.

## Context pack
- this story file
- plan/01-architecture/architecture.md §6 (frontend patterns)
- frontend/src/api/client.ts, frontend/src/test/handlers.ts
