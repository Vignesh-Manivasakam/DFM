# US-058 Carry unresolved comments across file revisions
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — revision triage hook plus comment cloning helper.
Size: M

## Story
As a reviewer, I want unresolved comments from an earlier file version to carry forward cleanly when a new revision is uploaded, so that open issues are tracked until fixed.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Comment fields `carried_from`, `carried_from_version`, `resolved_in_version_number`, `is_unpinned`, `anchor` | EV comments query (all null/false) | OBSERVED (fields only) | High |
| Run field `prior_ai_findings_in_context: true` | EV drawing detail `ai_review_runs[]` | OBSERVED | High |
| Review field `addressed_in_version_number` | EV reviews query | OBSERVED (field only) | High |
| When carry-over happens, which comments, how positions are kept, what "unpinned" means | — | Unknown (cleaned internally for v1) | — |

## Detailed requirements
- **API (`POST /api/files/{id}/revisions/`):** Accepts optional `resolved_comment_ids: uuid[]` (in multipart field or follow-up `POST /api/versions/{new_id}/triage/` with `{resolved_comment_ids[]}`). When omitted, all open comments (`status="open"`, `ai_dismissed=false`) from the previous latest version are cloned onto the new version with `carried_from=<prev_comment_id>`, `carried_from_version=<prev_version_number>`.
- When `resolved_comment_ids` are supplied, those source comments on the prior version are marked `status="resolved"` with `resolved_in_version_number=<new_version_number>` and not cloned forward.
- For 2D PDFs: if cloned `comment.page > new_version.page_count`, set `is_unpinned=true` (keep comment in sidebar without a pin on a missing page); for 3D models (`kind="model"`): carry forward matching `anchor.target` (and `anchor.extra_faces`) if present in the new version's face map, else set `is_unpinned=true`.
- **UI:** New-revision upload dialog fetches prior open comments (`GET /api/comments/?version=<latest>&status=open`), renders a triage checklist (`"Mark fixed in this revision"`) before confirming upload, and flags carried comments in the sidebar with a `"From vN"` badge (and `"Unpinned"` badge when `is_unpinned=true`).
- **Permissions:** `admin` and `member` only; `billing_admin` → 403; cross-team → 404.

## Acceptance criteria
1. Uploading v2 with 2 open comments and 1 resolved comment carries only the 2 open comments into v2 with `carried_from_version=1`.
2. Marking 1 open comment fixed during revision upload marks it `resolved` with `resolved_in_version_number=2` and leaves only 1 open comment on v2.
3. If v2 has fewer pages than a carried comment's `page`, that comment is created on v2 with `is_unpinned=true`.

## Out of scope for first version
Automatic geometric re-anchoring of 2D/3D pins across modified geometry or shifted view layouts.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-058-01 | integration | upload v2 with 2 open + 1 resolved comment on v1 | v2 has 2 carried open comments |
| TC-058-02 | integration | upload v2 marking 1 comment fixed | v1 comment resolved (`resolved_in_version_number=2`), v2 gets 1 carried comment |
| TC-058-03 | integration | 3-page v1 -> 1-page v2 with comment on page 3 | carried comment has `is_unpinned=true` |
| TC-058-04 | integration | model v2 missing `face-4` | carried 3D comment has `is_unpinned=true` |
| TC-058-05 | component | revision upload modal toggles one comment fixed | submits `resolved_comment_ids` |

## Agent hints
- Files: `backend/files/services.py`, `backend/comments/services.py`, `backend/comments/migrations/`, `frontend/src/features/files/NewVersionModal.tsx`, `frontend/src/features/comments/CommentCard.tsx`.
- Verify: `cd backend && uv run pytest files comments -q`; `cd frontend && npm run test -- src/features/comments`.

## Dependencies
- Stories: US-036, US-053.

## Context pack
- this story; `plan/01-architecture/data-model.md` (`Comment`); `backend/comments/services.py`
