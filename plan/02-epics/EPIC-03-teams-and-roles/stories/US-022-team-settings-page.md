# US-022 Team settings page: members, roles, remove
Epic: EPIC-03 Teams and roles / Product: both / Status: READY
Suggested model tier: small-ok — one page plus two small endpoints.
Size: M

## Story
As an admin, I want to see team members, change their roles and remove them, so that access matches responsibilities.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Page sections: Team header with "Invite Member"; Organization (name); Total Members ("1 admin"); Seats; Your Role with description; Team Members table (MEMBER, ROLE, JOINED, "YOU" tag); Role Permissions card | EV settings Team tab text; screenshot `authenticated_settings_team_tab.png` | OBSERVED | High |
| `PATCH /api/team/members/{id}/role/ {role}`, `DELETE /api/team/members/{id}/` | P2 §2.13 | OBSERVED (paths, bundle) | Medium |
| "Upgrade to Pro to invite team members" and API Keys sections | same text | OBSERVED (billing-gated; out of scope) | High |

## Detailed requirements
### API
- `PATCH /api/team/members/{id}/role/` body `{"role": "admin"|"member"|"billing_admin"}` → 200 member object (as in `/api/team/` members). Admin only. Changing the last admin to another role → 400 `{"detail": "A team needs at least one admin."}` [INFERRED from SOLO_USER rule].
- `DELETE /api/team/members/{id}/` → 204. Admin only. Can't remove yourself here (use leave, US-024) → 400. Removing the last admin → 400. Removed user: membership deleted, their personal drive and files stay in the database but are inaccessible to the team [ASSUMED]; on next login `ensure_team_for` gives them a new team.
- Member of another team → 404.
### UI `/settings/team` (`features/settings/TeamPage.tsx`)
- Header "Team" and button "Add member" (opens US-023 dialog; hidden if not admin).
- Cards: Team name (editable inline for admins, PATCH /api/team/), Total members with admin count, Your role with description from the permissions table.
- Members table: avatar initials, name, email, "You" tag, role (select for admins, text for others), joined date, row menu "Remove" (admins, not on own row) with confirm dialog.
- Role permissions card listing the three roles and their ✓/✗ lines (static text).
- States: loading skeleton, error alert with retry, success toasts.
- No billing upgrade prompts, no API keys section (scope §5).

## Acceptance criteria
1. Given an admin, the page lists all members with role selects and remove actions (not on their own row).
2. When an admin changes a member to billing_admin, then the table updates and the API stored the role.
3. Given the only admin tries to demote themselves, then an error message shows and the role is unchanged.
4. Given a member, the page is read-only (no selects, no remove, no add button).
5. Removing a member asks for confirmation, then the row disappears.

## Out of scope
Adding members (US-023), leaving (US-024).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-022-01 | integration | admin PATCH role of member → billing_admin | 200 |
| TC-022-02 | integration | member PATCH role | 403 |
| TC-022-03 | integration | demote last admin | 400 |
| TC-022-04 | integration | DELETE member / self / last admin / other team | 204 / 400 / 400 / 404 |
| TC-022-05 | component | admin view (MSW) | selects and Remove visible |
| TC-022-06 | component | member view | read-only |
| TC-022-07 | component | remove → confirm → MSW 204 | row gone |

## Agent hints
1. Backend tests in `teams/tests/test_members_api.py`; component tests in `features/settings/TeamPage.test.tsx`.
2. Add the two endpoints using `CanManageTeam`; build the page with `useTeam()` hook in `src/api/useTeam.ts`.
- Files: teams/views.py, teams/urls.py, teams/services.py; frontend/src/api/useTeam.ts, src/features/settings/TeamPage.tsx.
- Verify: `cd backend && uv run pytest teams -q`; `cd frontend && npm run test -- src/features/settings`.

## Dependencies
US-021, US-013.

## Context pack
- this story; backend/teams/permissions.py; frontend/src/features/settings/ProfilePage.tsx (pattern)
