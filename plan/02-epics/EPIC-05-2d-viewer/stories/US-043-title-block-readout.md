# US-043 Title-block readout with hover highlight
Epic: EPIC-05 2D viewer / Product: A / Status: BLOCKED-BY-DATA (G3)
Suggested model tier: frontier-recommended — depends on AI extraction quality.
Size: M

## Story
As a reviewer, I want the AI to read the title block and highlight each field on the sheet when I hover it, so that I can check drawing number, revision, material and tolerances quickly.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Run option `enable_readout: boolean` | P2 §2.3 | OBSERVED (bundle) | Medium |
| `readout_data.title_block.<field>.bbox_percent {x_percent, y_percent, width_percent, height_percent}`; hover highlights the box | P1 §3.5 | OBSERVED (bundle reconstruction) | Low-Medium |
| Field list, UI location, whether it costs credits, real payload | — | Unknown | — |

## What is missing
A real `readout_data` payload, the list of fields, where the readout appears (sidebar tab?), and what the toggle in the run dialog looks like.

## Capture steps (product owner, manual; docs/replica-plan.md §5.0)
1. Open a reviewed drawing in the vendor viewer. Look for a title-block / readout panel or tab; screenshot it (`G03-readout-panel.png`).
2. Hover three fields (drawing number, revision, material); screenshot the highlight on the sheet each time.
3. With DevTools Network recording, reload the viewer; save `G03-readout.har`. Search the HAR for `readout` and copy the full JSON of that object into `notes.md`.
4. Open the "run review" dialog and screenshot all options (look for a readout toggle).
5. If a readout toggle exists, note whether enabling it changes credits.

## Provisional requirements (do not build until captured)
- Extend the US-071 output schema with `title_block` fields + `bbox_percent`; show a sidebar tab; hover draws a rectangle in the overlay (US-042).

## Acceptance criteria
To be written after capture.

## Out of scope
Editing title-block values.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-043-01 | component | hover a field with bbox | rectangle at the given percentages (after capture) |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-040, US-072; capture G3 steps above.

## Context pack
- this story; docs/replica-plan.md §5 (G3)
