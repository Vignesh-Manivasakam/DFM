# US-162 Drawing editor UI
Epic: EPIC-16 Generation / Product: B / Status: READY (D-31, pending US-145)
Suggested model tier: frontier-recommended — a vector editor is a large, stateful UI.
Size: M (placeholder; will become several stories)

## Story
As a designer, I want to edit views, dimensions, notes and the title block of a drawing document in the browser, so that I can finish a drawing without CAD software.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Editor route `/drawings/<id>/edit`; screenshots of the editor with a draft | E §1.2; EV `authenticated_draft_bracket_plate_editor.png`, `live_drawing_editor_draw-*.png` | OBSERVED | Medium |
| Element types line, circle, spline, dimension_linear, datum, tolerance_frame, feature, note | EV autodraft sample | OBSERVED | High |
| Title block 16 fields (name, unit, scale, partNo, drawnBy, sheetNo, material, revision, drawnDate, approvedBy, sheetTotal, companyName, approvedDate, surfaceFinish, generalTolerances, mass) | EV draft editor queries | OBSERVED | High |
| Tool set, shortcuts, snapping, editor "Autodraft" tab | — | Unknown (capture G9) | — |

## Decision needed (OQ-09)
If approved, capture G9 first (every toolbar, panel and one request per edit type) and split into: canvas + rendering of the 8 element types; selection/move; title-block form; dimension tool; note tool; undo/redo; save via US-161.

## Acceptance criteria
After the decision.

## Out of scope
Autodraft generation (US-160); exports (US-163).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-162-01 | component | render observed sample document | 43 elements drawn (after decision) |

## Agent hints
- Approved to try in v1 per `D-31`, gated on spike `US-145` passing feasibility.

## Dependencies
US-161, US-145; decision D-31; capture G9.

## Context pack
- this story; EPIC-16 epic.md
