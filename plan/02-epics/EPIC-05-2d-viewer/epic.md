# EPIC-05 2D viewer
Product: A (header and version switcher shared with B)

## Goal
Open a drawing at `/drawing/:id` and see its PDF pages sharply at any zoom, with an overlay layer that places pins and clouds by percentage coordinates.

## Scope
In: pdf.js page rendering, page navigation, zoom/fit, viewer header with version switcher, percent overlay component (pins and clouds), title-block readout (blocked).
Out: creating comments (EPIC-06), AI review UI (EPIC-08), 3D viewer (EPIC-12).

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-040 | 2D viewer: render PDF pages, page navigation, zoom | READY |
| US-041 | Viewer header and version switcher | READY |
| US-042 | Percent-coordinate overlay for pins and clouds | READY |
| US-043 | Title-block readout with hover highlight | BLOCKED-BY-DATA (G3) |

Note: US-042 depends on US-050 (comment list API) for real data. It can be built against MSW fixtures first, if EPIC-06's US-050 is done in parallel.

## Exit criteria
- E2E: open an uploaded 3-page PDF, change page, zoom in and out; pins from fixtures stay on the same features (TC-042 checks).
- First page visible within 3 s for a 20 MB PDF on the PC (measured in US-134).

## Runnable milestone
M2: upload a PDF and view it.
