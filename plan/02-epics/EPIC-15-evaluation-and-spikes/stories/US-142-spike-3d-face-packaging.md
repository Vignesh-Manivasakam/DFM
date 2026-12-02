# US-142 Spike: 3D face packaging
Epic: EPIC-15 Evaluation and spikes / Product: B / Status: READY
Suggested model tier: frontier-recommended — OCCT + three.js performance experiment.
Size: M (time-box: 2 days)

## Story
As the tech lead, I want to compare ways of packaging CAD faces for the browser, so that face picking is exact and fast on large parts.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor face ids `face-N`; claim of one mesh node per face in the Autodraft faces preview | P2 §5, §8.3; E §2.3 (no raw evidence file) | OBSERVED (bundle) / unverified | Low-Medium |
| Alternative: single mesh + `_FACE_ID` attribute + shader | P1 §6 (design) | design only | — |
| Our default: one mesh per part + face ranges (DR-10 B) | tech-stack DR-10 | PROVISIONAL | — |

## Question
For parts with ~2 000 and ~10 000 faces: compare option A (one mesh per face, named `face-N`) vs option B (one mesh per part + sidecar `faces.json` triangle ranges) vs option C (single mesh per part + custom per-vertex `face_id` buffer attribute for GPU/raycast lookup). Measure FPS while orbiting, picking correctness, highlight latency, GLB size, and conversion time.

## Method
1. Generate parts with OCP (plate with a grid of filleted holes) at ~2 000 and ~10 000 faces (`spikes/faces/make_parts.py`).
2. Export all three packagings (A per-face meshes, B sidecar `faces.json`, C per-vertex `face_id` buffer attribute) from the same tessellation.
3. Minimal Vite page in `spikes/faces/web/` with R3F loading each GLB variant; Playwright script measures average FPS over a 10 s scripted orbit, time from hover to highlight, and picks 200 random screen points comparing picked face id against a CPU ground truth (raycast on the B-rep-derived ranges).
4. Run on the PC (RTX 2000 Ada) in Chrome.

## Success criteria
- Compare B vs C (and A baseline): pick the simplest packaging reaching ≥ 90 % of best FPS at 10 000 faces with 100 % picking correctness.

## Output
`eval/results/spike-142-faces.md` with the numbers and a proposed decisions-log entry finalising DR-10 (D-11).

## Acceptance criteria
1. All three packaging options (A, B, C) measured at both sizes.
2. Picking correctness reported.
3. Decision proposal written.

## Out of scope
Draco compression; production code.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-142-01 | unit | ranges partition for generated part | contiguous, complete |
| TC-142-02 | manual | Playwright FPS script on A, B, and C GLBs | benchmark numbers recorded |
| TC-142-03 | unit | per-vertex `face_id` buffer attribute export | attribute length equals vertex count and maps cleanly to `face-N` ids |

## Agent hints
- Files: spikes/faces/make_parts.py, export_variants.py, web/ (small Vite app), measure.spec.ts, eval/results/spike-142-faces.md.
- Can start right after US-001 (only needs Python + OCP and Node).
- Stop at the time-box.

## Dependencies
US-001.

## Context pack
- this story; plan/01-architecture/tech-stack.md (DR-10, DR-11)
