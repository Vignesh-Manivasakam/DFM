# US-059 Annotated PDF export
Epic: EPIC-06 Comments / Product: A / Status: READY
Suggested model tier: frontier-recommended — PDF coordinate systems (bottom-left origin, page rotation, crop boxes) cause off-by-flip errors.
Size: M

## Story
As an engineer, I want to download the drawing with numbered pins and a comment table, so that I can send the review to people outside the tool.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Annotated PDF: numbered pins burned in + comment table appended | P1 §2.9 #10 (`GET /files/{id}/annotated-pdf/`); P1 §2.2 | OBSERVED (public API docs) | Medium |
| Endpoint per version `GET /api/versions/{id}/annotated-pdf/` | api-catalogue | INFERRED | — |
| Library choice pypdf + reportlab | DR-08 | plan decision | — |
| Which comments are included (open only?) and table columns | — | ASSUMED | — |

## Detailed requirements
### API
`GET /api/versions/<id>/annotated-pdf/?open_only=1` (`1|true` = open comments only, excluding `resolved` and `dismissed`; `0|false` = all comments; default `1`) → `application/pdf`, `Content-Disposition: attachment; filename="<name>-V<n>-comments.pdf"`. Generated synchronously (files ≤20 MB, typical < 3 s); if generation takes over 30 s it's acceptable for v1 [ASSUMED]. Version with `pdf_status` not completed → 409. Other team → 404; billing_admin → 403.
### Generation (`comments/export.py`)
1. Read the version's PDF with pypdf.
2. For each page with comments, create an overlay page in reportlab with the same media box. Convert percentages to PDF points: `X = left + x% / 100 × width`, `Y = top − y% / 100 × height`, using the page's **crop box** (falls back to media box) — PDF origin is bottom-left. Handle `/Rotate` 90/180/270 by rotating the overlay coordinates.
3. Draw pins as filled circles (radius 7 pt) with white numbers; clouds as rectangles (2 pt stroke) with the number at the top-left. Numbering identical to the sidebar (US-053 `numbering.ts` rule: order by `created_at` across the version).
4. Merge overlays onto pages.
5. Append table pages: columns `#`, `Page`, `Status`, `Source` (User/AI), `Author`, `Comment` (wrapped), `Suggested fix` (AI only), `Replies` (count). Header with file name, version and export date.
### UI
Viewer File menu: "Download with comments" opens a small export popover with checkbox `"Open comments only"` (checked by default → passes `open_only=1`; unchecked passes `open_only=0`) and download button.

## Acceptance criteria
1. A 1-page PDF with a pin at (50, 50) exports with a circle centred within 2 pt of the page centre.
2. A rotated (90°) page places the pin at the same visual position as in the viewer.
3. The appended table lists every included comment with its number matching the sidebar.
4. `open_only=1` (default) excludes `resolved` and `dismissed` comments; `open_only=0` includes all comments.

## Out of scope
Replies text in the table; DXF original export with markup.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-059-01 | unit | `pct_to_pdf(50, 50, box 0,0,600,800)` | (300, 400) |
| TC-059-02 | unit | `pct_to_pdf(10, 20, box)` | (60, 640) |
| TC-059-03 | unit | rotated 90 page mapping | expected point (write the formula test) |
| TC-059-04 | pipeline | fixture PDF + 2 comments | output page count = input + 1 table page; text "1" extractable |
| TC-059-05 | integration | `open_only=1` with 1 resolved + 1 dismissed | table rows = open count only |
| TC-059-06 | integration | other team | 404 |
| TC-059-07 | manual | open export in a PDF reader | pins over the same features as the viewer |
| TC-059-08 | component | export popover default state & toggle | checkbox defaults checked (`open_only=1`); unchecking requests `open_only=0` |

## Agent hints
1. Write `comments/tests/test_export.py` with the pure mapping tests first.
2. Implement `comments/export.py` (pure functions + `build_annotated_pdf(version, include)`), then the view.
- Files: backend/comments/export.py, views.py, urls.py, tests/test_export.py; frontend/src/features/viewer/ViewerHeader.tsx.
- Avoid: PyMuPDF (AGPL); y-axis without flipping.
- Verify: `cd backend && uv run pytest comments/tests/test_export.py -q`.

## Dependencies
US-053, US-038.

## Context pack
- this story; backend/comments/serializers.py; frontend/src/features/comments/numbering.ts
