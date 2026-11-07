# US-140 AI evaluation harness
Epic: EPIC-15 Evaluation and spikes / Product: both / Status: READY
Suggested model tier: small-ok — a CLI, a JSON format and scoring maths.
Size: M

## Story
As the product owner, I want to score AI reviews against labelled drawings and models, so that prompt and model changes are judged by numbers, not impressions.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor runs internal evals with ground truth and human match verdicts | P2 §2.7 (`/api/internal/evals/...`, `human_verdict`, `human_matched_finding_indexes`) | OBSERVED (bundle names) | Low |
| Vendor claims 69 % → 83 % detection on a benchmark | P1 §2.4 (blog) | OBSERVED (claim) | Low |
| Format and metrics | — | ASSUMED (our design) | — |

## Detailed requirements
### Label format (`$EVAL_DATA_DIR/<set>/labels.json`)
```json
{"set":"drawings-v1","items":[
  {"id":"d001","file":"d001.pdf","kind":"drawing","profile":null,
   "defects":[{"id":"d001-1","page":1,"box":{"x":40,"y":20,"w":10,"h":6},"category":"missing_tolerance","text":"Ø12 bore has no tolerance","severity":"major"}]},
  {"id":"m001","file":"m001.step","kind":"model","defects":[{"id":"m001-1","faces":["face-12"],"category":"sharp_internal_corner","text":"..."}]}]}
```
Boxes in page percent (same convention as comments).
### CLI (`eval/run.py`)
`uv run python -m eval.run --set drawings-v1 --feature drawing_review --provider frontier [--profile-file p.md] [--limit 5]`
- Runs the **same handler code** as the app (`ai.handlers.drawing_review` / `model_review`) via Django setup, on temporary in-memory Version-like objects (helper `eval/adapter.py` creates throwaway DB rows in a separate test database `EVAL_DATABASE_URL`, then deletes them).
- Saves raw outputs to `eval/results/<date>-<set>-<feature>-<provider>/outputs/*.json`.
### Scoring (`eval/score.py`)
- 2D match: a finding matches a defect if same page and the finding point lies inside the defect box expanded by 5 percentage points on each side; each defect matches at most one finding (greedy by distance to box centre).
- Metrics per run: precision = matched findings / findings; recall = matched defects / defects; localisation hit rate = among findings judged correct by a human (optional `judgements.json`), share inside the expanded box; JSON validity rate; latency p50/p95; tokens and estimated cost (`EVAL_PRICE_PER_1K_IN/OUT` env).
- 3D match: finding's `face_ids` intersect the defect's `faces`.
- Optional human judging: `uv run python -m eval.judge <run-dir>` prints each unmatched finding and asks y/n (is it a real issue?) → `judgements.json`; precision is then reported twice (strict and judged).
- Report `summary.md` with a metrics table and per-item details; `compare` subcommand diffs two runs.

## Acceptance criteria
1. With the fake provider and a 2-item sample set in `eval/samples/`, `eval.run` produces outputs and `summary.md` with precision/recall numbers that match a hand calculation.
2. Matching rules behave as specified (box expansion, one-to-one).
3. No real keys or company files are committed; samples are synthetic.
4. Re-running the same set with the fake provider gives identical scores.

## Out of scope
A web UI for evals; CI integration with real providers.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-140-01 | unit | point at box edge + 4.9 / + 5.1 points | match / no match |
| TC-140-02 | unit | 2 findings near 1 defect | one match |
| TC-140-03 | unit | precision/recall on a small table | hand-calculated values |
| TC-140-04 | integration | fake run on samples | summary.md written |
| TC-140-05 | unit | 3D face intersection | match |

## Agent hints
- Files: eval/run.py, eval/score.py, eval/adapter.py, eval/samples/labels.json (+ generated sample PDFs), eval/tests/test_score.py.
- Verify: `cd backend && uv run pytest ../eval/tests -q`; `uv run python -m eval.run --set samples --feature drawing_review --provider fake`.
- Avoid: duplicating handler logic in the harness (import it).

## Dependencies
US-006 (handlers from US-071/US-103 plug in when they exist).

## Context pack
- this story; backend/ai/handlers.py; backend/ai/providers/
