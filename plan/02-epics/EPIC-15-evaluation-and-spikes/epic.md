# EPIC-15 Evaluation and spikes
Product: both

## Goal
Measure AI quality on our own labelled data and settle the riskiest unknowns with time-boxed experiments before the features that depend on them are hardened.

## Scope
In: evaluation harness; spikes on 2D finding localisation, 3D face packaging, 3D review content quality, local model benchmark, Autodraft feasibility (after OQ-09).
Out: production features. Spike code lives in `eval/` or `spikes/` and isn't merged into apps unless a later story says so.

## Stories
| ID | Title | Status | Can start after |
|---|---|---|---|
| US-140 | AI evaluation harness | READY | US-006 |
| US-142 | Spike: 3D face packaging | READY | US-001 (start early) |
| US-141 | Spike: 2D finding localisation | READY | US-140, US-070 |
| US-144 | Spike: local model benchmark | READY | US-140 |
| US-143 | Spike: 3D review content quality | READY | US-102, US-140 |
| US-145 | Spike: Autodraft feasibility | DECISION-NEEDED (OQ-09) | US-101, US-140 |

Each spike ends with a report in `eval/results/` and a proposed entry for `plan/04-open-questions/decisions-log.md`. The product owner accepts or rejects it.

## Exit criteria
- The harness scores a labelled set reproducibly (same inputs, same scores with the fake provider).
- Decisions logged for DR-10 (face packaging), localisation approach, and the local-vs-frontier table in hardware-and-models.md.

## Prerequisite (product owner)
An internal evaluation set: 20–40 drawings and 10–20 STEP parts with labelled defects (format in US-140), stored outside git if confidential (`EVAL_DATA_DIR`).
