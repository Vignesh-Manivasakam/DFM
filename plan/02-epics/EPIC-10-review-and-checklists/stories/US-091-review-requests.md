# US-091 Review requests to teammates
Epic: EPIC-10 Review and checklists / Product: both / Status: BLOCKED-BY-DATA (G11)
Suggested model tier: small-ok — once the flow is known.
Size: M

## Story
As an engineer, I want to ask specific teammates to review a version (optionally with a checklist), so that sign-off responsibility is clear.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/reviews/requests/?version=` returns `[]` | EV query `review-requests` | OBSERVED (empty) | High |
| "Reviewers" button in the viewer header | EV viewer screenshot | OBSERVED | High |
| Checklists are picked "when you ask for a review" | EV Checklists settings text | OBSERVED | High |
| `past_reviewers: []` on drawing detail | EV drawing detail | OBSERVED (field) | High |
| Request fields, statuses, notifications, who can be asked | — | Unknown | — |

## What is missing
Request object shape, the create flow, request states (pending/done?), and how a request links to decisions and checklists.

## Capture steps (product owner, manual; docs/replica-plan.md §5.0)
1. Needs a second vendor account in your team (a trial may not allow it; if not, use a vendor demo — see docs/replica-plan.md §5.2).
2. On a drawing, click "Reviewers". Screenshot every state of the panel/dialog (`G11-reviewers-panel.png`).
3. With Network recording, request a review from the second user, choosing a checklist if offered. Save `G11-review-request.har`; copy the POST body and response into `notes.md`.
4. Log in as the second user; screenshot how the request appears (inbox, list badge, email). Complete the review with a decision; save the HAR.
5. Copy `GET /api/reviews/requests/?version=` before and after.

## Provisional requirements (do not build until captured)
- `ReviewRequest(version, requested_by, reviewer, checklist, status, created_at, completed_at)`; completing a human decision closes the request.

## Acceptance criteria
To be written after capture.

## Out of scope
Email notifications (US-094).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-091-01 | integration | create request | defined after capture |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-090; capture G11.

## Context pack
- this story; plan/01-architecture/data-model.md (ReviewRequest)
