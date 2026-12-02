# US-145 Spike: Autodraft feasibility
Epic: EPIC-15 Evaluation and spikes / Product: B / Status: READY (D-31)
Suggested model tier: frontier-recommended — projection geometry plus AI dimensioning.
Size: M (time-box: 5 days)

## Story
As the product owner, I want to know whether we can generate useful dimensioned 2D drawings from STEP parts, so that I can decide if Autodraft belongs in v1.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor Autodraft output document: views front/left/iso with origins and scale; 43 elements of 8 types (line 21, dimension_linear 7, circle 4, spline 4, datum 3, tolerance_frame 2, feature 1, note 1); elements linked via `startConnection`/`endConnection`; 5 assumptions (threads, datums, dimensioning, general_tolerance, material) with `source: "guess"`; title block 16 fields; settings A4, first-angle, line widths 0.18/0.35 | EV `autodraft_generated_sample.json`; P3 §2.8 | OBSERVED | High |
| Generation takes 2–4 minutes; ≤50 MB STEP | P1 §2.3 | OBSERVED (docs) | Medium |
| Datum picking A/B/C on faces with AI guesses | EV face-picking screenshot; P2 §5 | OBSERVED | Medium |

## Decision needed (OQ-09)
(a) out of v1 → close; (b) run this spike, then decide; (c) in v1 → still run this spike first.

## Question (if run)
Can we produce (1) correct hidden-line orthographic projections with OCCT (`HLRBRep_Algo`), (2) an AI-proposed dimension set from the US-102 summary that a checker rates usable on ≥60 % of simple prismatic parts, within 4 minutes?

## Method
1. Projections: OCCT HLR for front/top/left + iso → 2D polylines in our own document JSON (shape modelled on the observed element types, our own schema).
2. Dimensioning: frontier model receives the summary + view geometry ids and returns dimension proposals referencing edges; render to SVG.
3. Rate 10 simple parts with an engineer (usable / fixable / unusable).

## Success criteria
≥60 % usable-or-fixable, projections correct on 10/10 parts, ≤4 min per part.

## Output
`eval/results/spike-145-autodraft.md` with rendered examples and a go/no-go proposal for EPIC-16.

## Acceptance criteria
1. Ten parts processed with ratings.
2. Go/no-go proposal logged.

## Out of scope
Editor, exports, threads detection.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-145-01 | unit | HLR of the fixture plate front view | outer rectangle 80×5 present |
| TC-145-02 | manual | engineer rating | recorded |

## Agent hints
- Approved for v1 feasibility spike under `D-31`; gates `EPIC-16`.
- Files: spikes/autodraft/*.py, eval/results/spike-145-autodraft.md.

## Dependencies
US-101, US-140; decision D-31.

## Context pack
- this story; evidence/autodraft_generated_sample.json (structure reference only)
