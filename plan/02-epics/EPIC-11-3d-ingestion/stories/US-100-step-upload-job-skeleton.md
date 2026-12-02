# US-100 STEP upload and conversion job skeleton
Epic: EPIC-11 3D ingestion / Product: B / Status: READY
Suggested model tier: small-ok — mirrors the DXF branch of US-037.
Size: S

## Story
As an engineer, I want to upload a STEP model into the library, so that it can be converted and reviewed in 3D.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Version fields `step_file`, `glb_file`, `glb_status`, `glb_error` | EV drawing detail | OBSERVED | High |
| STEP formats `.step`, `.stp`; upload limit 500 MB | P1 §2.2–2.3 | OBSERVED (docs/bundle) | Medium |
| Conversion polled about every 3 s | P1 §3.10 | OBSERVED (reconstruction) | Medium |
| `kind: "model"` for STEP files | data-model.md | INFERRED | Medium |

## Detailed requirements
### Upload branch (in `files/services.py`)
- Extension `.step`/`.stp` and content starting with `ISO-10303-21;` (after optional whitespace/BOM) → else 400 "Not a valid STEP file."
- Size ≤ `MAX_UPLOAD_MB_STEP` (default 500) → else 400.
- Create `ReviewFile(kind="model")`, `Version(step_file=..., file empty, page_count=0, glb_status="pending", glb_error_code=null)`, enqueue `cad.tasks.convert_step(version_id)` on queue `cpu`.
- Uploads must stream to disk (Django `FILE_UPLOAD_MAX_MEMORY_SIZE` default keeps big files on disk; set `DATA_UPLOAD_MAX_MEMORY_SIZE` appropriately) — no full-file reads in memory except the header check.
### Task skeleton (app `cad`)
`convert_step(version_id)`: set `running`; call `cad.pipeline.step_to_web(version)` (US-101 implements; here a stub raising `NotImplementedError` is caught → `failed` with `glb_error="Conversion not available yet."` and nullable structured `glb_error_code`: `model_unreadable | model_external_parts | model_too_complex | model_conversion_stuck`). Soft time limit `STEP_CONVERT_TIMEOUT_S` (default 900; soft timeout sets `model_conversion_stuck`).
### UI
- Upload dropzone accepts `.step,.stp` and shows the 500 MB limit.
- List rows for models show a cube icon and "Converting…" while `glb_status` is pending/running (poll the list every 3 s while any row is converting).
- The viewer (US-040 placeholder for models) shows "Converting model…", polling every 3 s, and renders a friendly localized failure message keyed by `glb_error_code` (falling back to `glb_error`).

## Acceptance criteria
1. Uploading `plate-4holes.step` creates a model with `glb_status="pending"` and enqueues the job.
2. A `.step` file not starting with `ISO-10303-21;` returns 400.
3. With the stub pipeline, the job ends `failed` with `glb_error` (and structured `glb_error_code` when mapped).
4. The list shows the converting state and then the final state without reload.

## Out of scope
The real conversion (US-101); 3D viewer (US-110).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-100-01 | integration | upload valid STEP (eager) | 201, kind model, job ran, failed with stub message |
| TC-100-02 | integration | bad header | 400 |
| TC-100-03 | integration | over size (setting lowered to 1 MB in test) | 400 |
| TC-100-04 | integration | `.stp` extension | accepted |
| TC-100-05 | component | list with converting model (MSW pending → failed) | "Converting…" then error badge |

## Agent hints
1. Write the STEP fixture generator first: `backend/tests/fixtures/make_step.py` using OCP (`BRepPrimAPI_MakeBox`, cut 4 cylinders with `BRepAlgoAPI_Cut`, `STEPControl_Writer`) → `plate-4holes.step` (80×60×5 mm, holes Ø4.2 at 10 mm from each corner).
2. Then the upload branch and the task.
- Files: backend/files/services.py, backend/cad/tasks.py, backend/cad/pipeline.py (stub), backend/tests/fixtures/make_step.py, frontend/src/features/library/UploadDropzone.tsx.
- Verify: `cd backend && uv run pytest cad files -q`.
- Stop if: `cadquery-ocp` doesn't install on the PC — log an OQ with the error (alternative: pythonocc-core via conda).

## Dependencies
US-030, US-007.

## Context pack
- this story; backend/files/services.py; backend/files/tasks.py (DXF pattern); backend/core/jobs.py
