# US-163 Drawing document exports
Epic: EPIC-16 Generation / Product: B / Status: READY (D-31, pending US-145)
Suggested model tier: small-ok — once the document schema exists (ezdxf, SVG, reportlab).
Size: M

## Story
As a designer, I want to export my drawing document to DXF, SVG and PDF, so that I can hand it to suppliers or continue in CAD.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/drawing-documents/{id}/export-dxf/?outline=`, `/export-svg/`, `/export-pdf/` | P2 §2.5 | OBSERVED (bundle only) | Low-Medium |
| Output appearance and DXF layer conventions | — | Unknown (capture G9 step 4) | — |

## Decision needed (OQ-09)
Only if the editor is in scope.

## Capture steps (if approved)
1. In the vendor editor, export DXF, SVG and PDF of the same draft; save the files and the HAR (`G09-exports.har`).
2. Open the DXF in a viewer and note layers, line types, text styles.

## Provisional requirements
- DXF via ezdxf (layers per line style), SVG by our renderer, PDF via reportlab; A4 first-angle per document settings; line widths from settings.

## Acceptance criteria
After the decision.

## Out of scope
Import of DXF into drawing documents.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-163-01 | pipeline | export observed-shaped sample document to DXF | file opens with ezdxf (after decision) |

## Agent hints
- Approved to try in v1 per `D-31`, gated on spike `US-145` passing feasibility.

## Dependencies
US-161, US-145; decision D-31; capture G9.

## Context pack
- this story; EPIC-16 epic.md
