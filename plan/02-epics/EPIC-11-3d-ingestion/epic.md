# EPIC-11 3D ingestion
Product: B

## Goal
STEP uploads become web-viewable meshes with stable face IDs (`face-N`), model information in the observed shape, and a compact geometry summary for the AI. The 3D AI review ships once capture G7 is available.

## Scope
In: STEP upload branch and conversion job; OCP tessellation per face → GLB + `faces.json` + `model_info`; geometry summary; model info panel; 3D AI review (blocked).
Out: assemblies with external references; PMI rendering beyond listing; Autodraft (EPIC-16).

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-100 | STEP upload and conversion job skeleton | READY |
| US-101 | STEP to GLB with face map and model info | READY (face packaging PROVISIONAL, DR-10 / US-142) |
| US-102 | Geometry summary for AI review | READY |
| US-104 | Model info panel | READY (needs US-110) |
| US-103 | 3D AI review with face-referenced findings | BLOCKED-BY-DATA (G7) |

## Exit criteria
- The generated fixture plate (80×60×5 mm, 4 × Ø4.2 holes) converts to a GLB whose face map has 10 faces, and `model_info.parts[0].faces == 10` (matches the observed count for a similar part, P3 §2.6).
- A 50 MB STEP converts within the worker time limit on the PC (measured in US-134).

## Runnable milestone
Upload a STEP; `glb_status` becomes completed; the GLB downloads.
