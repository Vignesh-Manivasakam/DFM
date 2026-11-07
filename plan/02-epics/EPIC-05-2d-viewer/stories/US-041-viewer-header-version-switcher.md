# US-041 Viewer header and version switcher
Epic: EPIC-05 2D viewer / Product: both / Status: READY
Suggested model tier: small-ok — header layout and a menu bound to the URL.
Size: S

## Story
As a reviewer, I want to see where a file lives and switch between its versions, so that I review the right revision.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Header: app icon, breadcrumb "<drive> / <name>", version badge `V1`, menus File, Version, View, Help; right side: share icon, "Reviewers" button, comments count button | EV `authenticated_drawing_viewer_detailed.png` | OBSERVED | High |
| Toolbar row: select, comment, cloud tools | same | OBSERVED | High |
| `versions[]` with `version_number`, `uploaded_at`, `uploaded_by` | EV drawing detail | OBSERVED | High |

## Detailed requirements
`features/viewer/ViewerHeader.tsx` (shared by 2D and 3D):
- Left: app icon (link to `/drawings`), breadcrumb `<drive name> / <file name>`, badge `V<n>` of the shown version.
- Menus:
  - File: "Download original" (`/api/versions/<id>/original/`), "Download PDF" (2D only, `/file/`), "Download with comments" (US-059 adds; hidden until then), "Rename" (US-035 dialog).
  - Version: list of versions newest first ("V2 · 7 Nov 2026 · Vera M"), the current one checked; selecting sets `?version=<id>`; "Upload new version" (US-036).
  - View: "Fit width", "Zoom in", "Zoom out" (2D; call the viewer's zoom API); 3D items added in US-110.
  - Help: a link to `VITE_HELP_URL` if set, else hidden.
- Right side: comments count button (open comments of the shown version) toggling the sidebar (US-053 wires it); "Review" button placeholder (US-073/US-090 wire it). Share icon hidden until EPIC-13.
- When an older version is shown, a yellow bar: "You are viewing V1. Latest is V2." with "Go to latest".
- Toolbar row below the header is provided by the viewer (tools are added in US-051/US-052).

## Acceptance criteria
1. The header shows drive name, file name and `V<n>`.
2. Selecting V1 in the Version menu loads V1 and shows the "viewing V1" bar.
3. "Go to latest" returns to the latest version and removes `?version`.
4. Download original triggers the authenticated download URL.

## Out of scope
Sharing, reviewers panel, comments sidebar content.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-041-01 | component | drawing with 2 versions | menu lists V2, V1 |
| TC-041-02 | component | choose V1 | URL `?version=<v1>`, bar shown |
| TC-041-03 | component | Go to latest | bar hidden, param removed |
| TC-041-04 | component | kind model | "Download PDF" hidden |

## Agent hints
1. Component tests in `features/viewer/ViewerHeader.test.tsx`.
2. Build the header with Mantine `Menu`; read and write `version` via `useSearchParams`.
- Files: src/features/viewer/ViewerHeader.tsx, src/features/viewer/strings.ts, src/features/viewer2d/ViewerPage.tsx.
- Verify: `cd frontend && npm run test -- src/features/viewer`.

## Dependencies
US-040, US-036.

## Context pack
- this story; frontend/src/features/viewer2d/ViewerPage.tsx
