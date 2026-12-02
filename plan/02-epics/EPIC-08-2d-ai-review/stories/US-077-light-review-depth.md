# US-077 Light review depth
Epic: EPIC-08 2D AI review / Product: A / Status: BLOCKED-BY-DATA (G3)
Suggested model tier: small-ok — once the difference is known.
Size: S

## Story
As an engineer, I want a cheaper, faster "light" review, so that I can screen many sheets before a full review.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `depth: "light" | "deep"` request parameter | P2 §2.3 | OBSERVED (bundle) | Medium |
| Light = 2 credits per sheet in drawing sets | P1 §2.11; P2 §2.9 | OBSERVED (docs) | Medium |
| What light does differently (fewer checks? cheaper model? fewer findings?) and where it's offered in the UI | — | Unknown | — |

## What is missing
What a light review does differently from deep, where it is offered, and its real cost.

## Capture steps (product owner, manual; docs/replica-plan.md §5.0)
1. Open the vendor "run review" dialog on a single drawing; screenshot every option (`G03-run-options.png`). Note whether a light option exists outside drawing sets.
2. If offered, run a light review on the same drawing that already has a deep review. Save the HAR from trigger to completion (`G03-light-review.har`).
3. Copy the trigger request body, the completed status response and the usage-ledger change into `notes.md`.
4. Compare: number of findings, summary length, duration, credits charged.
5. If light only exists in binders, open a >10-page binder and screenshot where it's offered.

## Provisional requirements (do not build until captured)
- Accept `depth="light"`; `AI_USAGE_UNITS["drawing_review"]["light"] = 2`; a separate prompt or model setting chosen from the capture. Decide via OQ-16.

## Acceptance criteria
To be written after capture and OQ-16.

## Out of scope
Binders (US-123).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-077-01 | integration | POST depth light | defined after capture |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-073; capture G3; OQ-16.

## Context pack
- this story; docs/replica-plan.md §5 (G3)
