# US-141 Spike: 2D finding localisation
Epic: EPIC-15 Evaluation and spikes / Product: A / Status: READY
Suggested model tier: frontier-recommended — experimental design and interpretation.
Size: M (time-box: 3 days)

## Story
As the product owner, I want to know how accurately AI findings land on the right feature, and which simple technique improves it, so that 2D pins are trustworthy.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Findings carry percent coordinates | P3 §2.3 | OBSERVED | High |
| How the vendor computes them | RP row 50; P1 §4 is a design | Unknown | — |
| Candidate methods (CV/OCR catalogue, vector text) | P1 §4.3 (design options) | ASSUMED as hypotheses | — |

## Question
Which approach gives the best localisation hit rate on our evaluation set at acceptable cost: (A) model outputs x/y directly on full pages (US-071 baseline); (B) higher resolution via 2×2 page tiles with tile-relative coordinates mapped back; (C) baseline + normalized PDF text spans & percent bounding boxes extracted via `pypdfium2` alongside page PNGs (with OCR via PaddleOCR only for scanned pages) to snap coordinates to the nearest matching text box.

## Method
1. Use US-140 with the drawings set (≥20 drawings, labelled).
2. Run A, B, C with the same frontier vision model and prompt family (using the `pypdfium2` text-span payload from US-071 alongside page PNGs for C; B and C prompt variants kept in `spikes/localisation/`).
3. Record: localisation hit rate, recall, precision, tokens, latency, cost per page.
4. Also run A with two image sizes (`AI_PAGE_MAX_PX` 2048 vs 3072).

## Success criteria
- Recommend the cheapest method with hit rate ≥ 80 % on correct findings (ASSUMED bar; PO may change), or report that none reaches it.

## Output
`eval/results/spike-141-localisation.md` (tables, examples with screenshots of misplaced pins), and a proposed decisions-log entry: chosen method + changes needed in US-071 (as a follow-up story proposal, not code).

## Acceptance criteria
1. All three methods were run on the same set; numbers are in the report.
2. The recommendation names the method, its cost per page and its hit rate.
3. No spike code is merged into `backend/` apps.

## Out of scope
Training custom detection models (P1 §4 design) — only mention if all methods fail.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-141-01 | unit | tile → page coordinate mapping (tile (1,0) of 2×2, point 50/50) | page (75, 25) |
| TC-141-02 | unit | snapping picks the text box containing the quoted value | expected box centre |
| TC-141-03 | manual | report reviewed by PO | accepted / rejected in decisions log |
| TC-141-04 | unit | normalized `pypdfium2` text-span + bbox extraction helper | text spans carry valid `[0, 100]` top-left percent bounding boxes matching page PNGs |

## Agent hints
- Files: spikes/localisation/run_variants.py, tiles.py, snap.py, tests, eval/results/spike-141-localisation.md.
- Needs real API keys in env; never commit outputs that contain company drawings.
- Stop at the time-box and report partial results.

## Dependencies
US-140, US-070 (and US-071 for the baseline prompt).

## Context pack
- this story; eval/README; backend/ai/handlers.py, rasterize.py
