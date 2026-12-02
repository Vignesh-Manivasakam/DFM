# US-086 Profile picker in the run dialog
Epic: EPIC-09 Profiles and references / Product: both / Status: READY
Suggested model tier: small-ok — a select bound to an existing list.
Size: S

## Story
As an engineer, I want to pick a review profile when I start a review, so that the AI checks what matters for this part.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Run request `{review_profile_id}` | P3 §2.3 | OBSERVED | High |
| Last chosen profile remembered in the browser | EV `evidence/authenticated_query_cache_dump.json` / browser state (an observed localStorage selection key) | INFERRED | Medium |
| "General analysis" default option | EV settings text | OBSERVED | High |

## Detailed requirements
- In the run dialog (US-073): a select "Review profile" listing "General analysis (default)" then the team's profiles for the file's kind (`drawing` for PDF/DXF, `cad` for models), in `position` order. Below it, a read-only preview of the selected profile's instructions (first 5 lines).
- Remember the last selection per file kind in localStorage under our own key `reviewhub.selectedProfile.<file_kind>`; ignore it if the profile no longer exists.
- Start sends `review_profile_id` (omitted for General analysis).
- Link "Manage profiles" → `/settings/review-profiles`.

## Acceptance criteria
1. The select lists General analysis plus the team's profiles of the right kind.
2. Choosing a profile and starting sends its id; the run's `review_profile_name` matches.
3. Reopening the dialog preselects the last choice.
4. A remembered profile that was deleted falls back to General analysis.

## Out of scope
Multiple profiles per run.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-086-01 | component | MSW profiles (2 drawing, 1 cad), drawing file | 3 options |
| TC-086-02 | component | select + start | POST body has `review_profile_id` |
| TC-086-03 | component | localStorage holds deleted id | General analysis selected |
| TC-086-04 | e2e | create profile, run review | run summary shows profile name |

## Agent hints
- Files: frontend/src/features/review/RunReviewDialog.tsx, ProfileSelect.tsx, src/api/useReviewProfiles.ts.
- Verify: `cd frontend && npm run test -- src/features/review`.

## Dependencies
US-073, US-080.

## Context pack
- this story; frontend/src/features/review/RunReviewDialog.tsx
