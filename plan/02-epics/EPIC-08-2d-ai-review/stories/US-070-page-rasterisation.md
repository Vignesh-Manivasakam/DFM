# US-070 Page rasterisation for AI input
Epic: EPIC-08 2D AI review / Product: A / Status: READY
Suggested model tier: small-ok — one pure function around pypdfium2, with clear inputs and outputs.
Size: S

## Story
As the review worker, I want PNG images of each drawing page at a fixed size, so that I can send them to the AI provider and crop them for follow-up questions.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Versions have a viewable PDF (`file`) and `page_count` | P3 §2.1; data-model.md Version | OBSERVED | High |
| Reviews read page images (vision model) | hardware-and-models.md §2 | INFERRED (frontier vision model chosen, DR-12) | High |
| pypdfium2 as server PDF library | tech-stack.md DR-08 | decision | — |
| Long edge 2048 px, PNG, cache on disk | — | ASSUMED (tuned later by US-141) | — |

## Detailed requirements
### Data / function
- New module `backend/ai/rasterize.py` with:
  - `rasterize_page(version, page: int, max_px: int | None = None) -> Path`
  - `rasterize_all(version, max_px: int | None = None) -> list[Path]` (pages `1..version.page_count`, in order).
- Source: the version's viewable PDF (`version.file`). For DXF versions this is the converted PDF. If `version.pdf_status` is `pending`, `running` or `failed`, raise `RasterizeError("PDF not ready")`. [INFERRED from US-037 status fields]
- Output: `MEDIA_ROOT/pages/<version_id>/page-<n>-<max_px>.png`. If the file exists, return it without re-rendering (cache). [ASSUMED]
- Scale: the page's longer side becomes `max_px` pixels (default `settings.AI_PAGE_MAX_PX`, default 2048, from env `AI_PAGE_MAX_PX`). Keep the aspect ratio, white background, RGB. [ASSUMED]
- `page` is 1-based. Page < 1 or > page_count → `ValueError`.
- No API endpoint and no job of its own: callers (US-071, US-076) already run inside a job.

### Permissions
None (internal function).

## Acceptance criteria
1. Given a 3-page PDF version, when `rasterize_all` is called, then 3 PNG paths are returned in page order and each image's longer side is 2048 px.
2. Given a page already rendered, when `rasterize_page` is called again, then the same path is returned and the file's modification time is unchanged.
3. Given `max_px=1024`, when called, then the longer side is 1024 px and the file name contains `1024`.
4. Given page 0 or page 4 on a 3-page PDF, when called, then `ValueError` is raised.
5. Given a DXF version with `pdf_status="pending"`, when called, then `RasterizeError` is raised.

## Out of scope
- Tiling, cropping (US-076 crops), OCR (US-141), sending images anywhere.
- Deleting cached images (later admin job).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-070-01 | unit | `tests/fixtures/sample-3page.pdf` → `rasterize_all` | 3 paths; `PIL.Image.open(p).size` max side = 2048 |
| TC-070-02 | unit | call `rasterize_page(v, 1)` twice | same path; mtime unchanged |
| TC-070-03 | unit | `max_px=1024` | longer side 1024; name `page-1-1024.png` |
| TC-070-04 | unit | page 0, page 4 | `ValueError` |
| TC-070-05 | unit | version with `pdf_status="pending"` | `RasterizeError` |
| TC-070-06 | unit | landscape A3 fixture | width = 2048, height < 2048 |

## Agent hints
1. Write the tests in `backend/ai/tests/test_rasterize.py`, using factories for Version from US-030 and `settings.MEDIA_ROOT` set to `tmp_path` (pytest `settings` fixture).
2. Implement with `pypdfium2.PdfDocument(path)`, `page.get_size()`, `scale = max_px / max(w, h)`, `page.render(scale=scale).to_pil().convert("RGB").save(out)`.
3. Add `AI_PAGE_MAX_PX` to `config/settings.py` (read from env, default 2048) and to `.env.example`.
- Files: `backend/ai/rasterize.py`, `backend/ai/tests/test_rasterize.py`, `backend/config/settings.py`, `.env.example`, `backend/pyproject.toml` (add `pypdfium2`, `pillow` if missing).
- Pattern to copy: the storage paths helper in `core/storage.py` (US-030) if one exists.
- Avoid: PyMuPDF (AGPL licence, DR-08); rendering inside API views; reading the PDF over HTTP.
- Verify: `cd backend && uv run pytest ai/tests/test_rasterize.py -q`, then `uv run pytest -q` and `uv run ruff check . && uv run ruff format --check .`
- Stop and log a question if: the fixture PDFs from US-030 don't exist (don't create large binaries yourself; a 3-page fixture can be generated in the test with `reportlab` if it's already a dependency).

## Dependencies
- Stories: US-030.
- Data or decisions: none.

## Context pack
- this story file
- plan/01-architecture/data-model.md (Version)
- plan/01-architecture/tech-stack.md DR-08
- backend/files/models.py
