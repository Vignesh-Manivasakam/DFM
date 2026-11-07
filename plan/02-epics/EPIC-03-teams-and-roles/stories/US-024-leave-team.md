# US-024 Leave team with last-admin guard
Epic: EPIC-03 Teams and roles / Product: both / Status: READY
Suggested model tier: small-ok — one endpoint, one button.
Size: S

## Story
As a team member, I want to leave a team, so that I no longer see its files; but the team must never be left without an admin.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/team/leave/` | P2 §2.13 | OBSERVED (path) | Medium |
| `can_leave_team: false`, `cannot_leave_reason: "SOLO_USER"` | EV team state | OBSERVED | High |
| Last admin among several can't leave | — | INFERRED from the SOLO_USER rule | Medium |

## Detailed requirements
### API `POST /api/team/leave/`
- Solo member → 400 `{"detail": "You are the only member of this team.", "code": "SOLO_USER"}`.
- Only admin while other members exist → 400 `{"detail": "Make another member an admin before leaving.", "code": "LAST_ADMIN"}`.
- Otherwise: delete the membership → 204. On next login `ensure_team_for` creates a new team for the user.
- `/api/team/` exposes the same reasons (`can_leave_team`, `cannot_leave_reason`), computed by one shared function `leave_block_reason(user)`.
### UI
On `/settings/team`, a "Leave team" button at the bottom. Disabled with a tooltip showing the reason when `can_leave_team` is false. Confirm dialog; on success, log out the client cache and navigate to `/drawings` (the next `/me` call returns the new team).

## Acceptance criteria
1. Given a solo user, the button is disabled and the API returns 400 SOLO_USER.
2. Given the only admin among 2 members, the API returns 400 LAST_ADMIN.
3. Given a member in a 2-person team, leaving returns 204 and the team has 1 member.

## Out of scope
Transferring file ownership; deleting the team.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-024-01 | integration | solo leaves | 400 SOLO_USER |
| TC-024-02 | integration | last admin with a member | 400 LAST_ADMIN |
| TC-024-03 | integration | member leaves | 204 |
| TC-024-04 | unit | `leave_block_reason` 3 cases | matches |
| TC-024-05 | component | `can_leave_team:false` | button disabled with reason |

## Agent hints
1. Tests first; add `leave_block_reason` to `teams/services.py`, reuse it in the team serializer.
- Files: teams/services.py, teams/views.py, teams/urls.py, frontend/src/features/settings/TeamPage.tsx.
- Verify: `cd backend && uv run pytest teams -q`; `cd frontend && npm run test -- src/features/settings`.

## Dependencies
US-021.

## Context pack
- this story; backend/teams/services.py, serializers.py
