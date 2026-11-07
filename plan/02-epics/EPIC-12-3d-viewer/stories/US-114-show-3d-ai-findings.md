# US-114 Show 3D AI findings on faces
Epic: EPIC-12 3D viewer / Product: B / Status: BLOCKED-BY-DATA (G7)
Suggested model tier: small-ok — reuses US-113 once the finding shape is known.
Size: S

## Story
As an engineer, I want 3D AI findings shown on the faces they refer to, so that I see where each issue is on the part.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Hovering a finding highlights the CAD face | P1 §6.1 (described behaviour) | OBSERVED (docs/marketing description) | Low |
| 3D finding/comment payload | — | Unknown (capture G7 steps 3–5) | — |

## What is missing
How a 3D finding references geometry (one face, several faces, a point) and how the UI shows multi-face findings.

## Capture steps
Same as US-103 (capture G7), plus:
1. Find a finding that refers to several faces (e.g. a pocket); hover it and screenshot which faces light up.
2. Click it and screenshot the camera position.

## Provisional requirements (do not build until captured)
- AI comments with `anchor.face_ids` render one pin at the first face centre; hover/select highlights all `face_ids` (US-111 `highlightFaces`).

## Acceptance criteria
To be written after capture.

## Out of scope
Assembly clash visualisation.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-114-01 | component | AI comment with 3 face_ids | defined after capture |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-103, US-113; capture G7.

## Context pack
- this story; US-103 story file
