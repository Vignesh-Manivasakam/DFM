# US-110 3D viewer: load GLB, orbit, view cube, home
Epic: EPIC-12 3D viewer / Product: B / Status: READY
Suggested model tier: frontier-recommended — camera framing and R3F setup details matter.
Size: M

## Story
As an engineer, I want to open a model and rotate, pan and zoom it, so that I can inspect it without CAD software.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| three.js + React Three Fiber + drei; GLTFLoader | P1 §3.1, §3.6; P2 §1 | OBSERVED (bundle) | Medium |
| View cube (LEFT/FRONT/BOTTOM labels) top-right and a home button below it | EV `live_autodraft_face_picking-*.png` (Autodraft page, used as UI reference) | OBSERVED | Medium |
| Light grey background, part in grey-blue | same | OBSERVED | Medium |
| Same route `/files/:id`, viewer chosen by `kind` | architecture.md §1 | plan decision | — |

## Detailed requirements
`features/viewer3d/ModelViewer.tsx`, rendered by `ViewerPage` when `file.kind === "model"` and `glb_status === "completed"` (pending/failed states from US-100 stay).
- Load `GET /api/versions/<id>/glb/` with drei `useGLTF` (no Draco needed). Material: `MeshStandardMaterial` light grey-blue, `flatShading: false`, plus edges overlay (`EdgesGeometry`, threshold `25°` — starting value chosen by us, tunable after usability testing, dark grey lines) for CAD readability.
- Lighting: ambient 0.6 + two directional lights; background `#f4f6f8`.
- Camera: perspective, fov 35; on load and on "Home", fit the model's bounding sphere (drei `Bounds` with `fit clip observe margin={1.2}`).
- Controls: drei `TrackballControls` (unconstrained 3D CAD tumbling, rotate/pan/zoom, damping enabled).
- View cube: drei `GizmoHelper` + `GizmoViewcube` top-right; clicking a face of the cube animates to that view.
- Home button under the cube; keyboard `H` = home.
- View menu (US-041 header) gains "Home view" and "Show edges" toggle.
- Expose a viewer API via ref: `home()`, `focusPoint(point, normal)`, `highlightPart(index)` (stub for US-104), plus the face API added in US-111.
- Loading: progress text from `useProgress`; error: "Could not load the 3D model" + retry.

## Acceptance criteria
1. Opening the converted fixture plate shows the whole part centred.
2. Dragging rotates; wheel zooms; Home restores the initial view.
3. Clicking "FRONT" on the cube turns the camera to look along the front axis.
4. "Show edges" toggles the edge lines.
5. A failed GLB request shows the error state.

## Out of scope
Face picking (US-111); pins (US-113); measurements.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-110-01 | unit | `fitDistance(radius=50, fov=35, margin=1.2)` helper | expected distance (formula `r*margin/sin(fov/2)`) |
| TC-110-02 | component | ViewerPage with kind model + completed (R3F test renderer or mocked Canvas) | ModelViewer mounted |
| TC-110-03 | component | kind model, glb pending | converting message |
| TC-110-04 | e2e | fixture plate | canvas visible; screenshot comparison not required; no console errors; Home button works |
| TC-110-05 | unit / component | edges config & viewer controls | `EdgesGeometry` uses `25°` threshold and viewer mounts `TrackballControls` |

## Agent hints
1. Pure camera helper in `features/viewer3d/camera.ts` with unit tests first; component tests mock `@react-three/fiber` Canvas.
- Files: src/features/viewer3d/ModelViewer.tsx, camera.ts, ViewerControls.tsx, src/features/viewer2d/ViewerPage.tsx, src/features/viewer/ViewerHeader.tsx.
- Avoid: custom shaders; loading the GLB with fetch outside the loader (cookies are sent automatically same-origin).
- Verify: `cd frontend && npm run test -- src/features/viewer3d`; `npx playwright test e2e/viewer3d.spec.ts`.

## Dependencies
US-101, US-041.

## Context pack
- this story; frontend/src/features/viewer2d/ViewerPage.tsx; plan/01-architecture/tech-stack.md (DR-11)
