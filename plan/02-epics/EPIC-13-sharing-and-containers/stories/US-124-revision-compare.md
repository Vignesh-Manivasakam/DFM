# US-124 Revision compare
Epic: EPIC-13 Sharing and containers / Product: both / Status: DECISION-NEEDED (OQ-21)
Suggested model tier: frontier-recommended — visual diff of PDF pages or 3D meshes is non-trivial
Size: M

## Story
As a reviewer, I want to compare two versions of a file, so that I can see what changed and check whether earlier findings were addressed.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| A help article "reviews: revision comparison" exists | P1 §2.1 (`/en/help/reviews/`) | OBSERVED (title only) | Low |
| Comment fields `carried_from`, `carried_from_version`, `resolved_in_version_number`, `is_unpinned` | EV comment list | OBSERVED (null values) | High for existence |
| Review decision field `addressed_in_version_number` | EV `reviews` query | OBSERVED (null) | High for existence |
| What the compare view shows (overlay, side by side, highlighted differences) | none | UNKNOWN | — |

## Decision needed (OQ-21)
See `plan/04-open-questions/open-questions.md` (`OQ-21`) for product decisions required before implementation:
1. 2D comparison UX: side-by-side synchronized pan/zoom, pixel red/green overlay diff, or both.
2. Scope: 2D PDF visual diff only in v1 vs adding 3D STEP mesh overlay diff.
3. Metadata/comment diff: side-by-side summary of resolved vs carried-forward comments (`US-058`) and review decisions.

## Acceptance criteria
To be finalised after `OQ-21`.

## Out of scope
Carrying comments forward (US-058). Automatic AI comparison of versions.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-124-01 | manual | (placeholder) open compare for v1 and v2 | finalised after `OQ-21` |

## Agent hints
- Do not implement. Status is DECISION-NEEDED (`OQ-21`). Stop and ask the product owner.

## Dependencies
- Stories: US-041
- Data or decisions: `OQ-21`

## Context pack
- this story file
- plan/01-architecture/data-model.md (Comment, ReviewDecision)
- plan/04-open-questions/open-questions.md (`OQ-21`)
