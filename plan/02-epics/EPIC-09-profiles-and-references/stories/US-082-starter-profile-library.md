# US-082 Starter profile library
Epic: EPIC-09 Profiles and references / Product: both / Status: DECISION-NEEDED (OQ-10)
Suggested model tier: small-ok — seed data and a copy action.
Size: S

## Story
As a new team, I want ready-made starter profiles for common processes, so that I get useful reviews before writing my own.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor offers 13 drawing and 4 3D profiles (CNC, sheet metal, welding, 3D printing, casting, DFM cost, aerospace, automotive, medical, structural steel, early-stage, incoming inspection, general tolerancing; 3D: CNC, sheet metal, 3D printing, assembly release) | P1 §2.6–2.7; P2 §3 | OBSERVED (docs) | Medium |
| Profile fields `is_starter`, `library_key` | EV profile list | OBSERVED | High |
| "Looking for inspiration? Browse AI Review Profiles →" | EV settings text | OBSERVED | High |

## Decision needed (OQ-10): what changes per option
| Option | Content | Work |
|---|---|---|
| (a) Write our own starter texts (recommended) | Our engineers write ~8 drawing + 4 CAD texts covering the same process areas; stored in `profiles/starters.py` with `library_key` | seed module, list endpoint, copy action |
| (b) Adapt vendor texts | needs legal clearance | same work |
| (c) Reuse verbatim | not recommended | same work |

## Requirements known regardless of option
- `GET /api/ai-review-profiles/library/?file_kind=` → static list `[{"library_key","name","file_kind","instructions"}]` [ASSUMED path; not in api-catalogue yet — add it there when the decision is made].
- `POST /api/ai-review-profiles/library/<library_key>/copy/` → creates a team profile with `is_starter=true`, `library_key` set.
- UI: "Browse starter profiles" dialog with cards and "Add to team".

## Acceptance criteria
To be finalised after OQ-10. Minimum: copying a starter creates an editable team profile with `is_starter: true`.

## Out of scope
Updating already-copied profiles when starters change.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-082-01 | integration | copy starter | 201, is_starter true, library_key set |
| TC-082-02 | unit | every starter ≤5000 chars and has file_kind | passes |

## Agent hints
- Don't start until OQ-10 is decided and the two endpoints are added to `api-catalogue.md`.
- Never paste vendor profile texts into the repo unless the decisions log says so.

## Dependencies
US-080; decision OQ-10.

## Context pack
- this story; plan/04-open-questions/open-questions.md (OQ-10)
