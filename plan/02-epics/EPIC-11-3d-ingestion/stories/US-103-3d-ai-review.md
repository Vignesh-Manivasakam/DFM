# US-103 3D AI review with face-referenced findings
Epic: EPIC-11 3D ingestion / Product: B / Status: BLOCKED-BY-DATA (G7)
Suggested model tier: frontier-recommended — prompt and face-reference validation.
Size: M

## Story
As an engineer, I want an AI review of my 3D model whose findings point at faces, so that manufacturability issues are visible on the part.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| 3D review exists: started/completed 4.9 s apart, `summary`, `recommendation: "approve"`, `credits_charged: 10` | P3 §2.6 | OBSERVED (partial) | High |
| 3D credits by STEP size: ≤2.5 MB 10, ≤7.5 MB 20, ≤10 MB 30, then +10 per ~3 MB up to 140 at 42.5 MB; larger files can't be reviewed | P1 §2.11, §2.3 | OBSERVED (docs) | Medium |
| 3D profiles (`file_kind: cad`) | EV settings tabs; P1 §2.7 | OBSERVED | High |
| Finding payload for 3D (face references, anchor) | — | **Unknown** (never captured) | — |

## What is missing
The full completed status response of a 3D review (findings array) and the comment objects it creates (location fields: `anchor`? face ids? point?).

## Capture steps (product owner, manual; docs/replica-plan.md §5.0)
1. Upload a small STEP with an obvious issue (e.g. a pocket with sharp internal corners, or a 0.8 mm wall) to the vendor app.
2. Open DevTools Network, run an AI review on the model; keep recording until it completes. Save `G07-3d-review.har`.
3. Copy the **full** `GET /api/ai-review/<id>/status/` completed response into `notes.md`.
4. Reload the viewer and copy the full `GET /api/comments/?version=<id>` response (look at `anchor`, `page`, `x_percent`, any `face` keys).
5. Hover a finding in the sidebar and screenshot the face highlight; click it and screenshot the camera move.
6. Note the credits charged and the file size.

## Provisional requirements (do not build until captured)
- Handler `model_review(run)`: our own prompt + the US-102 summary + profile instructions → schema `{summary, recommendation, findings[{issue, confidence, suggested_fix, face_ids[]}]}`; drop unknown face ids; materialise as comments with `anchor={"face_ids":[...], "face":"<first>", "point": center of first face, "normal": ...}`.
- Credits from the size table above; files > 42.5 MB → 400 "Model too large for AI review."

## Acceptance criteria
To be written after capture.

## Out of scope
Clash checks; PMI-based checks.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-103-01 | integration | fake model review with face ids | defined after capture |
| TC-103-02 | unit | credits table 2.4 MB / 8 MB / 43 MB | 10 / 30 / rejected (can be written now) |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-102, US-060, US-072; capture G7.

## Context pack
- this story; docs/replica-plan.md §5 (G7)
