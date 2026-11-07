# US-134 Large-file performance check
Epic: EPIC-14 Operations / Product: both / Status: READY
Suggested model tier: small-ok — measurement scripts and a report.
Size: S

## Story
As the product owner, I want measured load and conversion times for large files on the PC, so that I know the app is usable before the pilot.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Limits: PDF 20 MB, STEP 500 MB upload, 42.5 MB AI review, >10-page split | P1 §2.3 | OBSERVED (docs/bundle) | Medium |
| Budgets | — | ASSUMED (A-20) | — |

## Detailed requirements
Scripts in `eval/perf/` (run manually against the dev or prod-like stack):
- Generate test files: 50-page PDF and a ~20 MB PDF (reportlab with embedded images), STEP parts with ~2 000 and ~20 000 faces (OCP generator from US-100, many holes/fillets) and a ~100 MB STEP (repeated bodies).
- Measure:
  | Case | Budget (ASSUMED) |
  |---|---|
  | Upload 20 MB PDF on LAN | < 5 s |
  | First page visible (Playwright, `performance.now` until first canvas painted) | < 3 s |
  | Scroll through 50 pages | no page blank > 1 s |
  | STEP 20 000 faces conversion | < 120 s |
  | 100 MB STEP conversion | < 600 s, worker RAM < 8 GB |
  | 3D orbit FPS at 200k triangles (Playwright + `requestAnimationFrame` counter) | ≥ 50 fps |
  | Comments list with 300 comments | API < 300 ms, sidebar render < 500 ms |
- Output: `eval/perf/results/<date>.md` with numbers, machine info (`nvidia-smi`, CPU, RAM) and pass/fail per budget. Propose budget changes in the decisions log.

## Acceptance criteria
1. Scripts generate all test files without external downloads.
2. A results report exists with every case measured.
3. Any failed budget has an open question with a proposed fix.

## Out of scope
Load testing with many concurrent users (OQ-01).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-134-01 | manual | run `uv run python -m eval.perf.generate` | files created |
| TC-134-02 | manual | run `npx playwright test e2e/perf.spec.ts` and `uv run python -m eval.perf.convert` | report written |

## Agent hints
- Files: eval/perf/generate.py, eval/perf/convert.py, frontend/e2e/perf.spec.ts, eval/perf/README.md.
- Don't tune code in this story; only measure and report.

## Dependencies
US-040, US-110.

## Context pack
- this story; backend/tests/fixtures/make_step.py
