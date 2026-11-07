# US-058 Carry open comments to a new version
Epic: EPIC-06 Comments / Product: both / Status: BLOCKED-BY-DATA (G3 step 5)
Suggested model tier: frontier-recommended — position mapping between revisions is non-trivial.
Size: M

## Story
As a reviewer, I want open comments to follow the drawing into its next version, so that unresolved issues are checked again.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Comment fields `carried_from`, `carried_from_version`, `resolved_in_version_number`, `is_unpinned`, `anchor` | EV comments query (all null/false) | OBSERVED (fields only) | High |
| Run field `prior_ai_findings_in_context: true` | EV drawing detail `ai_review_runs[]` | OBSERVED | High |
| Review field `addressed_in_version_number` | EV reviews query | OBSERVED (field only) | High |
| When carry-over happens, which comments, how positions are kept, what "unpinned" means | — | Unknown | — |

## What is missing
The behaviour behind these fields: automatic or manual carry-over; only open comments or all; whether pins keep positions or become "unpinned"; how `resolved_in_version_number` gets set.

## Capture steps (product owner, manual; docs/replica-plan.md §5.0)
1. Take a vendor drawing with at least two open comments (one AI, one manual) and one resolved comment.
2. Record a HAR, then upload a modified PDF as a new version (Version → Upload new version). Save `G03-new-version.har`.
3. Open the new version. Screenshot the comments sidebar and the sheet (`G03-v2-sidebar.png`, `G03-v2-sheet.png`).
4. Reload with Network recording and copy the full `GET /api/comments/?version=<new>` response into `notes.md`; note the values of `carried_from`, `carried_from_version`, `is_unpinned`, `anchor`.
5. Resolve a carried comment in V2, then open V1 and copy the same comment's JSON (look at `resolved_in_version_number`).
6. Run an AI review on V2 and save its status response; check whether earlier findings are referenced.

## Provisional requirements (do not build until captured)
- On new version: copy open comments with `carried_from` set, same page and percentages; mark `is_unpinned` when the page no longer exists.

## Acceptance criteria
To be written after capture.

## Out of scope
Automatic geometric re-location of pins.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-058-01 | integration | upload V2 with 2 open comments on V1 | defined after capture |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-036, US-053; capture G3 step 5 (above).

## Context pack
- this story; plan/01-architecture/data-model.md (Comment)
