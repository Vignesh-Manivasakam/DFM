# US-124 Revision compare
Epic: EPIC-13 Sharing and containers / Product: both / Status: BLOCKED-BY-DATA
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

## Detailed requirements
Not specifiable yet. This story may share captures with US-058 (carrying comments to a new version).

## Capture steps (gap G3 step 5 and G11 step 7, from `docs/replica-plan.md` §5.1)
1. Take a drawing with open comments. Start a HAR. Upload a second version with a small visible change (e.g. one changed dimension). Save as `G3-new-version.har`.
2. Open version 2. Screenshot the comments sidebar: are old comments shown, marked as carried, or unpinned?
3. Look for a compare or diff entry in the Version menu (the viewer header has "File / Version / View / Help" menus, EV `authenticated_drawing_viewer_detailed.png`). Screenshot every option in the Version menu.
4. If a compare view exists, open it, screenshot each mode and save the HAR.
5. Repeat steps 1–4 with a STEP model (two versions).
6. Redact and save to `evidence/captures/G3-compare/`.

## Acceptance criteria
To be written when unblocked.

## Out of scope
Carrying comments forward (US-058). Automatic AI comparison of versions.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-124-01 | manual | (placeholder) open compare for v1 and v2 | changed area is visible |

## Agent hints
- Do not implement. Status is BLOCKED-BY-DATA. Stop and report.

## Dependencies
- Stories: US-041
- Data or decisions: captures G3 step 5, G11 step 7

## Context pack
- this story file
- plan/01-architecture/data-model.md (Comment, ReviewDecision)
