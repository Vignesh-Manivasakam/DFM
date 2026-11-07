# US-143 Spike: 3D review content quality
Epic: EPIC-15 Evaluation and spikes / Product: B / Status: READY
Suggested model tier: frontier-recommended — prompt experiments and judgement.
Size: M (time-box: 3 days)

## Story
As the product owner, I want to know whether a geometry summary is enough for useful 3D manufacturability findings, so that we decide how much geometry analysis to build.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor 3D review output refers to bounding size, holes, edge clearance | P3 §2.6 | OBSERVED | High |
| 3D profile focus areas (corner radii, wall thickness, hole ratios, bends, clashes) | P1 §2.7 | OBSERVED (docs) | Medium |
| Our summary content | US-102 | ASSUMED design | — |

## Question
With the US-102 summary as input: (A) summary only; (B) summary + 6 rendered views of the part (PNG from the GLB, headless); which gives better precision/recall on labelled 3D defects, and which defect categories need extra computed facts (e.g. internal corner radius, wall thickness map)?

## Method
1. US-140 with the STEP set (≥10 parts, labelled with face ids).
2. Draft the 3D review prompt (our own text) in `spikes/review3d/`.
3. Run A and B with the frontier model (and the best local 12–14B model from US-144 for A).
4. Per category, record recall; list missed defects and which fact would have revealed them.

## Success criteria
- Recommend the input format and up to 3 additional computed facts for US-102, with expected recall gain.

## Output
`eval/results/spike-143-review3d.md`; follow-up story proposals; input to US-103 once G7 is captured.

## Acceptance criteria
1. Both variants run on the same set with metrics per category.
2. Recommendation with concrete summary additions.

## Out of scope
Production handler (US-103).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-143-01 | unit | render 6 views script on fixture plate | 6 PNGs |
| TC-143-02 | manual | report reviewed by PO | decision logged |

## Agent hints
- Files: spikes/review3d/prompt.md, run.py, render_views.py, eval/results/spike-143-review3d.md.
- Stop at the time-box.

## Dependencies
US-102, US-140.

## Context pack
- this story; backend/cad/summary.py; eval/run.py
