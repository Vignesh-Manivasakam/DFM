# US-091 Assign review requests to teammates
Epic: EPIC-10 Review and checklists / Product: both / Status: READY
Suggested model tier: small-ok — standard request CRUD plus auto-close hook on decision.
Size: M

## Story
As an engineer, I want to assign specific teammates to review a file version (optionally attaching a checklist), so that sign-off accountability is explicit.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/reviews/requests/?version=` returns `[]` | EV query `review-requests` | OBSERVED (empty) | High |
| Reviewer control in viewer header | EV viewer screenshot | OBSERVED | High |
| Checklists are picked "when you ask for a review" | EV Checklists settings text | OBSERVED | High |
| `past_reviewers: []` on drawing detail | EV drawing detail | OBSERVED (field) | High |
| Request fields, states, auto-completion link | — | Internal schema designed for v1 | — |

## Detailed requirements
- **Data (`reviews`):** `ReviewRequest(id uuid, file_version FK Version, requested_by FK User, reviewer FK User, checklist FK Checklist nullable, status choices pending|completed|cancelled, created_at, completed_at nullable)`. Unique active `(file_version, reviewer)` constraint for `pending` requests.
- **API (`/api/reviews/requests/`):**
  - `GET /api/reviews/requests/?version={id}` (list requests for version) and `GET /api/reviews/requests/?assigned_to=me&status=pending` (my inbox).
  - `POST /api/reviews/requests/ {version, reviewer_ids[], checklist_id?}` → `201`; rejects cross-team or `billing_admin` reviewers (`400`).
  - `POST /api/reviews/requests/{id}/cancel/` → `200 status="cancelled"` (requester or admin only; others `403`).
  - **Auto-completion hook (`US-090`):** When `create_human_decision(reviewer, version, ...)` runs, automatically mark any `pending` `ReviewRequest` for `(version, reviewer)` as `completed` (`completed_at=now`) and attach `checklist_id` to the version if set on the request and none is attached yet.
- **UI:** `"Request Review"` button in viewer header opening teammate + optional checklist selector; left-rail/header badge showing count of my pending review requests.

## Acceptance criteria
1. Assigning two teammates creates 2 `pending` `ReviewRequest`s and attaches the selected checklist if none was attached.
2. Assigning a user from another team or a `billing_admin` returns 400.
3. When an assigned teammate submits `approve` or `request_changes` (`US-090`), their request automatically transitions to `completed`.

## Out of scope for first version
Email reminders (`US-094`), sequential multi-stage approval gates, due-date SLAs.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-091-01 | integration | POST request for 2 teammates + checklist | 201, 2 pending requests, checklist attached |
| TC-091-02 | integration | assign cross-team user or `billing_admin` | 400 |
| TC-091-03 | integration | assigned reviewer posts `ReviewDecision` | `ReviewRequest.status == "completed"` |
| TC-091-04 | integration | non-requester cancels | 403 |
| TC-091-05 | component | Request Review modal submits | invalidates requests query |

## Agent hints
- Files: `backend/reviews/{models.py,services.py,serializers.py,views.py,urls.py}`, `frontend/src/features/review/RequestReviewDialog.tsx`.
- Verify: `cd backend && uv run pytest reviews -q`; `cd frontend && npm run test -- src/features/review`.

## Dependencies
- Stories: US-090, US-093.

## Context pack
- this story; `plan/01-architecture/data-model.md`; `US-090`, `US-093`
