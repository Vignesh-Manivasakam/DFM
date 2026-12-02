# US-101 STEP to GLB with face map and model info
Epic: EPIC-11 3D ingestion / Product: B / Status: READY (face packaging PROVISIONAL until spike US-142)
Suggested model tier: frontier-recommended — OCCT tessellation, per-face triangle bookkeeping and glTF writing are error-prone.
Size: M

## Story
As an engineer, I want my STEP model converted into a web mesh that knows which triangles belong to which CAD face, so that I can view it and comment on faces.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor converts STEP server-side with Open CASCADE 7.9 and serves GLB | P3 §2.6 (`"Open CASCADE STEP translator 7.9 1"`); P1 §3.6 | OBSERVED | High |
| `model-info` shape `{pmi, tree[{id,name,part}], unit, parts[{name, faces}], stats{parts, triangles}, format, pmi_unit}` | P3 §2.6 | OBSERVED | High |
| Face IDs written as `face-<index>` | P2 §5; E §2.3 | OBSERVED (bundle) / unverified claim | Medium |
| One mesh per part + face map (option B) | DR-10 | PROVISIONAL (spike US-142) | — |
| Draco compression | P1 §3.6 | OBSERVED (vendor) — not needed for v1 | — |

Reference & internal schema (captured vendor JSON omitted):
- Reference report: `LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md` §2.6 (3D STEP conversion `model-info` shape)
- Internal schema (`GET /api/versions/{id}/model-info/` -> `200`, per `data-model.md` `Version.model_info` and `api-catalogue.md` `Files and versions`): `{"pmi": [], "tree": [{"id": str, "name": str, "part": int}], "unit": "mm", "parts": [{"name": str, "faces": int}], "stats": {"parts": int, "triangles": int}, "format": 1, "pmi_unit": "mm"}`. Populate `parts[].name` from the STEP product name (falling back to the uploaded file name if empty).

## Detailed requirements
### Pipeline `cad/pipeline.py::step_to_web(version)`
1. Read with `STEPCAFControl_Reader` (XCAF, keeps names) — fall back to `STEPControl_Reader` if XCAF fails. Units: convert to mm.
2. For each solid/shape part (in XCAF order): `BRepMesh_IncrementalMesh(shape, linear=0.1 mm or 0.1 % of bbox diagonal (larger), angular=0.5 rad, relative=False)`.
3. Iterate faces with `TopExp_Explorer(shape, TopAbs_FACE)` in a deterministic order; face index `i` counts across the whole model (0..F-1); public id `face-<i>`. For each face: `BRep_Tool.Triangulation`, apply location transform, respect face orientation (reverse winding for `TopAbs_REVERSED`), append vertices **without welding across faces** (each face its own vertices), compute per-vertex normals from the triangulation (or flat normals).
4. Write one glTF mesh per part (single primitive with POSITION, NORMAL, indices) using `trimesh` or `pygltflib`, node name = part name; save `glb_file`.
5. Write `faces.json`: `{"version":1,"parts":[{"part":0,"node":"<name>","faces":[{"id":"face-0","start":0,"count":24,"type":"plane","area_mm2":4800.0,"center":[x,y,z],"normal":[nx,ny,nz]|null,"radius_mm":null}]}]}` where `start`/`count` are triangle ranges in that part's index buffer; `type` from `BRepAdaptor_Surface.GetType()` (plane, cylinder, cone, sphere, torus, bspline, other); `normal` only for planes, `radius_mm` only for cylinders/cones(ref radius)/spheres. Store as `faces_file`.
6. `model_info` JSON in the observed shape: `tree` from XCAF labels (`n0`, `n1`…), `parts[{name, faces}]`, `stats{parts, triangles}`, `unit:"mm"`, `pmi:[]` (PMI out of v1), `format:1`, `pmi_unit:"mm"`.
7. `glb_status="completed"` (`glb_error_code=null`); on failure set `glb_status="failed"`, short human-readable `glb_error`, and structured `glb_error_code` (`model_unreadable` for corrupt/invalid STEP, `model_external_parts` for unresolved external assembly references, `model_too_complex` when triangle/face ceiling is exceeded, `model_conversion_stuck` on soft time limit).
### API
`GET /api/versions/<id>/glb/` (model/gltf-binary), `/faces/` (JSON), `/model-info/` (JSON) — team-scoped, 404 while not completed.

## Acceptance criteria
1. The fixture plate converts: `model_info.parts[0].faces == 10`, `stats.triangles > 0`, `faces.json` has 10 faces (6 plane + 4 cylinder).
2. The triangle ranges in `faces.json` exactly partition the index buffer (no gaps, no overlaps).
3. Face ids are stable: converting the same file twice gives identical `faces.json`.
4. The GLB loads in `trimesh.load` with the same triangle count as `stats.triangles`.
5. A corrupt or failing STEP sets `glb_status="failed"` with a readable `glb_error` and matching `glb_error_code`.

## Out of scope
Draco/meshopt compression; PMI; cross-revision face matching (P1 §6.2 signature idea is a design, not evidence).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-101-01 | pipeline | fixture plate | 10 faces; types 6 plane / 4 cylinder; radius 2.1 on cylinders |
| TC-101-02 | pipeline | ranges partition check | sum(count) == triangles; contiguous |
| TC-101-03 | pipeline | run twice | identical faces.json |
| TC-101-04 | pipeline | trimesh load GLB | triangle count matches |
| TC-101-05 | pipeline | truncated STEP | failed, glb_error set |
| TC-101-06 | integration | GET glb / faces / model-info after eager conversion | 200 with right content types |
| TC-101-07 | integration | other team | 404 |
| TC-101-08 | unit / integration | unreadable STEP / unresolved external refs / complexity cap / soft timeout | populates `glb_error_code` (`model_unreadable`, `model_external_parts`, `model_too_complex`, `model_conversion_stuck`) + `glb_error` |

## Agent hints
1. Write the pipeline tests first using the US-100 fixture generator.
2. Keep OCP calls in `cad/occ.py` (read, mesh, iterate faces) and data assembly in `cad/pipeline.py` so tests can check the bookkeeping on plain arrays.
- Files: backend/cad/occ.py, backend/cad/pipeline.py, backend/cad/views.py, backend/cad/urls.py, backend/cad/tests/test_pipeline.py.
- Avoid: welding vertices across faces; sorting faces by anything non-deterministic (e.g. hash); loading the whole GLB into the DB.
- Verify: `cd backend && uv run pytest cad -q`.
- Stop if: spike US-142 concluded "per-face meshes" — follow its decisions-log entry instead of step 4.

## Dependencies
US-100.

## Context pack
- this story; plan/01-architecture/tech-stack.md (DR-10); backend/cad/pipeline.py; backend/tests/fixtures/make_step.py
