# US-037 DXF upload with background conversion to PDF
Epic: EPIC-04 File library / Product: A / Status: READY
Suggested model tier: frontier-recommended — ezdxf rendering options and page sizing need care.
Size: M

## Story
As an engineer, I want to upload DXF drawings, so that I can review them like PDFs.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| DXF converted to PDF asynchronously; status pending → completed; review can be queued | P1 §2.2 | OBSERVED (docs) | Medium |
| Version fields `dxf_file`, `pdf_status`, `pdf_error`, `file` | EV drawing detail | OBSERVED | High |
| DXF limit 5 MB | P1 §2.3 | OBSERVED (bundle) | Medium |
| Conversion with ezdxf | DR-09 | plan decision | — |
| Client polls conversions about every 3 s | P1 §3.10 | OBSERVED (reconstruction) | Medium |

## Detailed requirements
### Upload
`POST /api/drawings/` with `.dxf` (≤ `MAX_UPLOAD_MB_DXF`, default 5): store in `Version.dxf_file`, `file` empty, `pdf_status="pending"`, `page_count=0`; enqueue `files.tasks.convert_dxf(version_id)` on queue `cpu` via `core.jobs.enqueue`. Response 201 as usual.
### Task `convert_dxf`
1. Set `pdf_status="running"`.
2. `ezdxf.readfile`; render modelspace with `ezdxf.addons.drawing` (matplotlib backend or the PyMuPDF-free `svg`/`pdf` backend available in the installed ezdxf version) to a single-page PDF sized to the drawing extents, white background, black lines.
3. Save to `Version.file`, `page_count=1`, `pdf_status="completed"`.
4. On any exception: `pdf_status="failed"`, `pdf_error` = short message (≤500 chars, no stack trace).
Time limit 120 s (Celery `soft_time_limit`).
### API/UI
- Version payload exposes `pdf_status`, `pdf_error` (OBSERVED names).
- Viewer (US-040) and list (US-032): while `pdf_status` is `pending|running`, show "Converting DXF…" and poll the drawing detail every 3 s; on `failed` show the error and offer "Download original" (US-038).
- AI review on a version with `pdf_status != completed` → 409 `{"detail":"File is still converting."}` (checked in US-060) [ASSUMED; vendor auto-queues instead].

## Acceptance criteria
1. Given a valid DXF fixture, when uploaded, then a job runs and the version ends `completed` with a 1-page PDF.
2. Given a corrupt DXF, then status `failed` with a non-empty `pdf_error`.
3. Given a 6 MB DXF, then upload returns 400.
4. While converting, the viewer shows the converting state and then the PDF without reload.

## Out of scope
Multi-layout/paperspace pages; DWG.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-037-01 | pipeline | fixture `sample.dxf` (generated: rectangle + circle + text) | PDF created, page_count 1 |
| TC-037-02 | pipeline | bytes "not a dxf" with .dxf name | failed, pdf_error set |
| TC-037-03 | integration | upload DXF (eager jobs) | 201, then completed |
| TC-037-04 | integration | 6 MB DXF | 400 |
| TC-037-05 | component | MSW pending → completed | converting text, then canvas |
| TC-037-06 | manual | 3 real organisation DXF files | visual fidelity acceptable; note issues in decisions log (DR-09) |

## Agent hints
1. Write the fixture generator `backend/tests/fixtures/make_dxf.py` and the pipeline tests first.
2. Implement `files/tasks.py::convert_dxf` and the upload branch in `files/services.py`.
- Files: files/tasks.py, files/services.py, backend/tests/fixtures/make_dxf.py, files/tests/test_dxf.py, frontend/src/features/viewer2d/ConvertingState.tsx.
- Avoid: PyMuPDF (AGPL, DR-08); blocking the request on conversion.
- Stop if: ezdxf can't render text fonts on the PC — log an OQ and render without text rather than adding system font packages.
- Verify: `cd backend && uv run pytest files/tests/test_dxf.py -q`.

## Dependencies
US-030, US-007.

## Context pack
- this story; backend/core/jobs.py; backend/files/services.py; plan/01-architecture/architecture.md §4.1
