# US-102 Geometry summary for AI review
Epic: EPIC-11 3D ingestion / Product: B / Status: READY
Suggested model tier: frontier-recommended — geometric feature extraction (holes, wall distances) with OCCT.
Size: M

## Story
As the 3D review feature, I need a compact, factual description of the model's geometry, so that a text model can reason about manufacturability and cite faces.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor 3D review summary mentions bounding size, hole diameters, hole depth, minimum edge clearance ("80 × 60 × 5 mm plate with four Ø4.2 mm through-holes … 7.9 mm minimum edge clearance") | P3 §2.6 | OBSERVED (output text) | High |
| 3D review profiles check corner radii, wall thickness, hole sizes and depth ratios, bend radii, clashes | P1 §2.7 | OBSERVED (docs) | Medium |
| Summary format and content | — | ASSUMED (our design; P1 §5's 2-tier graph is a design, not evidence) | — |

## Detailed requirements
`cad/summary.py::build_summary(version) -> dict`, computed at the end of the conversion job (US-101) and stored in `model_info["summary"]` (not returned by `/model-info/` to keep the observed shape: serve it at `/model-info/?include=summary` for debugging only).
Content (all lengths mm, rounded to 0.01):
```json
{"units":"mm","parts":[{"part":0,"name":"plate",
  "bbox":{"x":80.0,"y":60.0,"z":5.0},"volume_mm3":23722.9,"surface_area_mm2":10356.8,"is_closed_solid":true,
  "face_counts":{"plane":6,"cylinder":4},
  "holes":[{"faces":["face-6"],"diameter":4.2,"depth":5.0,"through":true,"axis":[0,0,1],"edge_clearance_min":7.9}],
  "min_wall_estimate":null,
  "planar_faces":[{"id":"face-0","area":4800.0,"normal":[0,0,1]}],
  "notes":[]}]}
```
Rules:
- Holes: concave cylindrical faces (normal points towards the axis) grouped by shared axis; diameter = 2r; depth = extent along the axis; `through` when the cylinder touches two opposite outer faces; `edge_clearance_min` = min distance from the hole axis to the part's outer boundary faces minus r (use `BRepExtrema_DistShapeShape`).
- `min_wall_estimate`: distance between pairs of parallel opposite planar faces with opposite normals (min), else null.
- `planar_faces`: top 30 by area. Size cap: total JSON ≤ 30 KB; if larger, keep the biggest 30 planar faces and 50 holes and add a note "truncated".
- Assemblies: one entry per part; plus `"clashes": null` (clash detection out of v1, note in `notes`).

## Acceptance criteria
1. For the fixture plate: bbox 80/60/5, 4 holes with diameter 4.2, depth 5, `through: true`, `edge_clearance_min` ≈ 7.9 (holes at 10 mm from edges).
2. `face_counts` equals the face types in `faces.json`.
3. The summary JSON is ≤ 30 KB for a generated part with 400 holes, with a "truncated" note.
4. Every face id in the summary exists in `faces.json`.

## Out of scope
The AI call (US-103); undercut and tool-access analysis.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-102-01 | pipeline | fixture plate | values as AC1 (tolerance 0.05) |
| TC-102-02 | pipeline | blind hole fixture (generated, depth 3 of 5) | `through: false`, depth 3 |
| TC-102-03 | pipeline | 400-hole generated plate | ≤30 KB, note truncated |
| TC-102-04 | unit | face id consistency | all ids in faces.json |

## Agent hints
1. Extend the fixture generator with a blind-hole and a many-holes part; write pipeline tests first.
- Files: backend/cad/summary.py, backend/cad/occ.py (helpers), backend/cad/pipeline.py (call), backend/cad/tests/test_summary.py, backend/tests/fixtures/make_step.py.
- Avoid: sending raw coordinates of every vertex; inventing features you can't compute reliably (write `null` instead).
- Verify: `cd backend && uv run pytest cad -q`.

## Dependencies
US-101.

## Context pack
- this story; backend/cad/occ.py, pipeline.py; plan/01-architecture/hardware-and-models.md §2 (3D review)
