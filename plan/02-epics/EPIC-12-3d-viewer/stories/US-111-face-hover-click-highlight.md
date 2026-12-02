# US-111 Face hover and click highlight
Epic: EPIC-12 3D viewer / Product: B / Status: READY
Suggested model tier: frontier-recommended — mapping raycast triangle indices to face ranges and drawing a sub-range highlight.
Size: M

## Story
As an engineer, I want faces to highlight when I hover and click them, so that I know exactly which CAD face I'm pointing at.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Raycast click gives `point`, world `normal`, `face` id, `part`, camera | P1 §3.7 | OBSERVED (bundle reconstruction) | Medium |
| Face ids `face-<n>` | P2 §5 | OBSERVED (bundle) | Medium |
| Face map with triangle ranges per face | DR-10 option B (US-101) | PROVISIONAL | — |
| Highlight colours | — | ASSUMED | — |

## Detailed requirements
- Load `GET /api/versions/<id>/faces/` (US-101 shape) with `useFaceMap(versionId)`.
- Pure helper `features/viewer3d/faceMap.ts`: `faceAtTriangle(partFaces, triangleIndex) -> faceId | null` using binary search over `start` (ranges sorted); `rangeOf(faceId)`.
- Pointer events on each part mesh (R3F `onPointerMove`, `onClick`): `event.faceIndex` is the triangle index → face id. Ignore clicks that were drags (pointer moved > 4 px between down and up).
- Highlight: for the hovered face and the selected face, render an overlay mesh that shares the part's geometry but draws only that range (`geometry.clone()` is not needed: create a `BufferGeometry` sharing attributes with `setIndex` sliced to the range, or use `geometry.addGroup` with two materials). Colours: hover light blue at 50 % opacity, selected blue; `polygonOffset` to avoid z-fighting.
- Cursor `pointer` over the model; tooltip optional (no).
- Click result object `FacePick = {target: {part_index, face_index}, face, node, hit_point:[x,y,z], hit_normal:[x,y,z] (world space, normalised), view:{eye:[...], look_at:[...]}}` emitted via `onFacePick` prop and kept as `selectedFace` state; `Esc` clears the selection.
- Viewer API: `highlightFaces(faceIds: string[], color?)` and `clearHighlight()` for US-113/US-114.

## Acceptance criteria
1. Hovering a hole face highlights only that cylinder's triangles.
2. Clicking selects it; `onFacePick` receives `face: "face-<n>"`, a point on the surface and a unit normal.
3. Dragging to rotate doesn't select.
4. `highlightFaces(["face-0","face-1"])` highlights both.
5. `faceAtTriangle` returns the right id at range boundaries.

## Out of scope
Creating comments (US-112); multi-select with modifiers.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-111-01 | unit | ranges [0-23],[24-31]; triangle 23 / 24 / 999 | face-0 / face-1 / null |
| TC-111-02 | unit | `rangeIndices(range, index array)` | correct slice |
| TC-111-03 | unit | world normal transform helper with a rotated matrix | normalised expected vector |
| TC-111-04 | component | simulate pointer events with mocked intersection (faceIndex 25) | onFacePick face-1 |
| TC-111-05 | component | down/up 10 px apart | no pick |
| TC-111-06 | e2e | click centre of the plate top | sidebar debug or test hook shows a plane face id |

## Agent hints
1. Pure helpers first (`faceMap.ts`, `pick.ts`) with unit tests.
- Files: src/features/viewer3d/faceMap.ts, pick.ts, FaceHighlight.tsx, ModelViewer.tsx, src/api/useFaceMap.ts.
- Avoid: one mesh per face at runtime (defeats DR-10); custom GLSL.
- Verify: `cd frontend && npm run test -- src/features/viewer3d`.
- Stop if: spike US-142 chose per-face meshes — then the face id is the mesh name; adapt `pick.ts` only and note it.

## Dependencies
US-110.

## Context pack
- this story; backend faces.json example in US-101; frontend/src/features/viewer3d/ModelViewer.tsx
