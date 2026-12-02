# US-043 Title-block metadata extraction & hover highlight
Epic: EPIC-05 2D viewer / Product: A / Status: READY
Suggested model tier: frontier-recommended — structured metadata plus bounding-box extraction.
Size: M

## Story
As a reviewer, I want the AI review to extract key title-block fields with bounding boxes and highlight each field on the sheet when hovered, so that I can verify part numbers, revisions, materials, and general tolerances rapidly.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Run option `enable_readout: boolean` | P2 §2.3 | OBSERVED (bundle) | Medium |
| `readout_data.title_block.<field>.bbox_percent {x_percent, y_percent, width_percent, height_percent}`; hover highlights the box | P1 §3.5 | OBSERVED (bundle reconstruction) | Low-Medium |
| Field list and UI location | — | Internal schema designed for v1 | — |

## Detailed requirements
- **API / Data:** Add `extract_title_block: bool = True` option on `POST /api/versions/{id}/ai-runs/` (enabled by default). Extend `AIRun.results` with `title_block: [{key, label, value, page, bbox_percent: {x_percent, y_percent, width_percent, height_percent}}]` supporting standard fields: `part_number`, `title`, `revision`, `material`, `surface_finish`, `general_tolerances`, `units`, `scale`. Validate and clamp boxes to `[0, 100]` (`US-071` postprocessor).
- **UI:** In the 2D viewer sidebar (`"Title Block"` tab alongside Comments and Review Decisions), render extracted key-value rows; hovering or focusing a row draws a translucent highlight box (`x_percent`, `y_percent`, `width_percent`, `height_percent`) inside the `US-042` SVG `Overlay.tsx` layer and navigates to `page` if on a different page.

## Acceptance criteria
1. A fake review run populates `results.title_block[]` with bounded `[0..100]%` boxes.
2. Hovering `"Material"` renders the overlay highlight rectangle at its exact percentage coordinates.
3. Unchecking `"Extract title block"` omits `title_block` extraction without failing the review.

## Out of scope for first version
OCR editing or bidirectional syncing of title-block fields back into source CAD files.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-043-01 | unit | clamp title-block `bbox_percent` (`x=95, w=12`) | clamped `w=5` |
| TC-043-02 | integration | fake review with `extract_title_block=true` | `results.title_block` populated |
| TC-043-03 | component | hover `part_number` row in sidebar | SVG highlight rect rendered at expected % |

## Agent hints
- Files: `backend/ai/{schemas.py,postprocess.py,prompts/,fixtures/drawing_review.json}`, `frontend/src/features/viewer2d/{Overlay.tsx,TitleBlockPanel.tsx}`.
- Verify: `cd backend && uv run pytest ai -q`; `cd frontend && npm run test -- src/features/viewer2d`.

## Dependencies
- Stories: US-042, US-071, US-073.

## Context pack
- this story; `US-042`, `US-071`
