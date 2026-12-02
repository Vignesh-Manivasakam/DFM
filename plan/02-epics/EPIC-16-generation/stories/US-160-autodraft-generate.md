# US-160 Autodraft: generate a drawing from STEP
Epic: EPIC-16 Generation / Product: B / Status: READY (D-31, pending US-145)
Suggested model tier: frontier-recommended — geometry projection plus AI dimensioning.
Size: M (will be split if approved)

## Story
As a designer, I want to generate a first dimensioned drawing from my STEP part, so that I start detailing from a draft instead of a blank sheet.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Flow: faces preview → optional datum picking (A/B/C, AI guesses shown dashed) → generate → poll → document | P3 §1.2; EV face-picking screenshot ("Pale faces with dashed letters are the assistant's guess") | OBSERVED | Medium-High |
| Status payload `{id, status, model_tier, document}`; assumptions threads/datums/dimensioning/general_tolerance/material with `source: "guess"` | P3 §2.8; EV autodraft sample | OBSERVED | High |
| Request `FormData {step_file, language, datums, part, profile}` | P2 §2.6 | OBSERVED (bundle) | Medium |
| ≤50 MB STEP; 2–4 minutes; 10 credits | P1 §2.3, §2.11; E §1.5 | OBSERVED (docs) | Medium |

## Decision needed (OQ-09)
Out of v1, or build after spike US-145 shows feasibility. If approved, split into: datum picking UI; generation job + document schema; assumptions panel with regenerate; save as draft.

## Provisional requirements
- Provisional endpoints are listed in `api-catalogue.md` under `## Provisional (Gated by US-145 / D-31)`.
- Our own document schema, modelled on the observed element types; no vendor prompts.

## Acceptance criteria
After the decision.

## Out of scope
Editor (US-162).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-160-01 | integration | generate on fixture plate (fake provider) | defined after decision |

## Agent hints
- Approved to try in v1 per `D-31`, gated on spike `US-145` passing feasibility.

## Dependencies
US-145; decision D-31; capture G8.

## Context pack
- this story; EPIC-16 epic.md
