# US-104 Model info panel
Epic: EPIC-11 3D ingestion / Product: B / Status: READY
Suggested model tier: small-ok — a read-only side panel.
Size: S

## Story
As an engineer, I want to see the model's parts, units and size in the viewer, so that I can confirm the right file and scale.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `model-info` fields tree, parts (name, faces), stats (parts, triangles), unit, pmi | P3 §2.6 | OBSERVED | High |
| Model tree panel in the vendor viewer | — | Unknown (capture G7 step 6) | — |
| Bounding size from the summary | US-102 | ASSUMED | — |

## Detailed requirements
Viewer side-panel tab "Model" (3D only):
- Units ("mm"), parts count, total faces, triangles.
- Tree list from `tree[]` (name; clicking a part selects/highlights its node in the viewer through the viewer API `highlightPart(index)`; if US-110 doesn't expose it, list only).
- Size: `bbox` x × y × z mm from `/model-info/?include=summary` (US-102).
- PMI: "No PMI in this file" when `pmi` is empty (PMI display out of v1).
- States: loading, error (with `glb_error` if conversion failed).

## Acceptance criteria
1. For the fixture plate the panel shows "1 part · 10 faces · <n> triangles · mm" and size "80 × 60 × 5 mm".
2. With empty `pmi`, the PMI line shows the empty message.
3. Clicking a part calls `highlightPart`.

## Out of scope
Editing names; PMI rendering.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-104-01 | component | MSW model-info (observed shape) + summary | values rendered |
| TC-104-02 | component | empty pmi | message |
| TC-104-03 | component | click part | viewer API called |

## Agent hints
- Files: frontend/src/api/useModelInfo.ts, src/features/viewer3d/ModelInfoPanel.tsx, strings.ts.
- Verify: `cd frontend && npm run test -- src/features/viewer3d`.

## Dependencies
US-110 (and US-101, US-102 for data).

## Context pack
- this story; frontend/src/features/viewer3d/ (from US-110)
