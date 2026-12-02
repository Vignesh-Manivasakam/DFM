# US-114 Highlight CAD faces for 3D automated review findings
Epic: EPIC-12 3D viewer / Product: B / Status: READY
Suggested model tier: small-ok — reuses 3D highlight & camera focus helpers from US-111/113.
Size: S

## Story
As an engineer, I want 3D automated review findings to highlight all affected CAD surfaces and focus the camera on them, so that I can verify geometric defects immediately.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Hovering a finding highlights the CAD face | P1 §6.1 (described behaviour) | OBSERVED (docs/marketing description) | Low |
| 3D finding/comment payload | — | Internal design for v1 (`US-103`) | — |

## Detailed requirements
- AI comments on `kind="model"` versions store `anchor: {target: {part_index, face_index}, extra_faces: [{part_index, face_index}], hit_point, hit_normal, view: {eye, look_at}|null}` (created by `US-103`).
- In `ModelViewer`: hovering a 3D finding card in the sidebar highlights `anchor.target` and every face in `anchor.extra_faces` using the warning tint; selecting the card calls `highlightFaces(...)`, dims non-highlighted parts to `15%` opacity (`opacity: 0.15`), and tweens the camera (`0.45 s`) to `anchor.view` (`eye`, `look_at`) if present or frames `anchor.hit_point` along `anchor.hit_normal` (both `0.45 s` tween duration and `15%` dimming opacity are starting values chosen by us, tunable after usability testing).
- Finding cards show the list of affected faces (derived from `target` + `extra_faces`, e.g. `"Faces 12, 14"`) and optional measured threshold badge (e.g. `"0.8 mm < 1.5 mm"`).
- Pin renders at `anchor.hit_point` using the same occlusion fade rules as `US-113` (`anchor.hit_normal`).

## Acceptance criteria
1. Given an AI comment with `anchor.target` and 2 entries in `anchor.extra_faces`, hovering its sidebar card highlights all 3 faces simultaneously.
2. Clicking the card focuses the camera on the finding (`0.45 s` tween) and dims surrounding parts (`15%` opacity).
3. Deselecting clears the dimming and highlight.

## Out of scope for first version
Multi-body interference volume Boolean meshes; custom GLSL heatmaps.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-114-01 | component | AI comment with `target` + 2 `extra_faces` hovered | `highlightFaces` called with all 3 faces |
| TC-114-02 | component | click 3D AI finding card | camera focus + `15%` part dimming triggered |
| TC-114-03 | component | Esc or click empty space | highlight & dimming cleared |

## Agent hints
- Files: `frontend/src/features/viewer3d/ModelViewer.tsx`, `frontend/src/features/comments/CommentCard.tsx`.
- Verify: `cd frontend && npm run test -- src/features/viewer3d src/features/comments`.

## Dependencies
- Stories: US-103, US-113.

## Context pack
- this story; `US-103`, `US-111`, `US-113`
