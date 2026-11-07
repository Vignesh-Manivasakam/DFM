# EPIC-12 3D viewer
Product: B

## Goal
View converted models in the browser (orbit, view cube, home), highlight faces on hover and click, create comments anchored to faces, and show 3D pins that fade when hidden behind geometry. Uses the same comments sidebar as 2D.

## Scope
In: R3F viewer at `/drawing/:id` for `kind=model`; face picking through `faces.json`; 3D comment creation with `anchor`; pins with occlusion fade; sidebar sync; showing 3D AI findings (blocked).
Out: section views, measurements, exploded views, PMI display.

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-110 | 3D viewer: load GLB, orbit, view cube, home | READY |
| US-111 | Face hover and click highlight | READY |
| US-112 | Create a comment on a 3D face | READY |
| US-113 | 3D pins with occlusion fade and sidebar sync | READY |
| US-114 | Show 3D AI findings on faces | BLOCKED-BY-DATA (G7) |

## Exit criteria
- E2E: open the fixture plate, click a hole face, post a comment; the pin appears; rotating the part so the pin is behind it makes it faded; selecting the comment in the sidebar highlights the face.
- 60 fps orbiting on the PC for a 200k-triangle model (US-134).

## Runnable milestone
M5: upload STEP, view in 3D, comment on faces.
