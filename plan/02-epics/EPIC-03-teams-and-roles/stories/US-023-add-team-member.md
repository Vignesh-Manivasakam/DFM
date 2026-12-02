# US-023 Add team member by email
Epic: EPIC-03 Teams and roles / Product: both / Status: READY
Suggested model tier: small-ok — one endpoint and one dialog.
Size: M

## Story
As an admin, I want to add a colleague to my team by email, so that they can work on our files.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| "Invite Member" button; invites list and pending seats exist | EV team page text; `invites: []`, `seats.pending` | OBSERVED | High |
| Vendor invite flow (email, acceptance) | not captured | — | Unknown |
| `POST /api/team/members/ {email, role}` | P2 §2.13 (alias path) | INFERRED (path); behaviour ASSUMED (A-16) | Low |

## Detailed requirements
Internal version (A-16): no email invitations. The admin adds an existing user, or pre-creates an account for an email that will log in via SSO later.
### API `POST /api/team/members/`
Body `{"email": "...", "role": "member"}` (role default `member`). Admin only.
- Email normalised to lowercase; must match `ALLOWED_EMAIL_DOMAINS` env list if set (e.g. `example.com`) → else 400.
- User exists and has **no** `Membership` → attach to `team` with `role` and ensure their personal drive exists (`D-40`).
- User exists in another team → 400 `{"detail": "This user already belongs to another team."}`.
- User doesn't exist → create inactive-password user (`set_unusable_password`), membership, personal drive. They log in via SSO (US-014) or an admin sets a password in the operator admin (US-130).
- Already a member → 400.
- Response 201 member object.
### UI
Dialog "Add member": Email field, Role select (Member default, Admin, Billing admin), "Add" button. Errors inline. On success: toast, team query invalidated.

## Acceptance criteria
1. Given an admin and a new email, when they add it as member, then a user and membership exist and the member appears in the table.
2. Given an email from a non-allowed domain (with `ALLOWED_EMAIL_DOMAINS` set), then 400.
3. Given a user already in another active team, then 400 with the message above.
4. Given a member (not admin), then 403.

## Out of scope
Sending emails; invite acceptance links; seat limits.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-023-01 | integration | new email | 201, user created with unusable password |
| TC-023-02 | integration | existing user with no membership | attached to default team; personal drive created |
| TC-023-03 | integration | user already in another team | 400 |
| TC-023-04 | integration | duplicate member | 400 |
| TC-023-05 | integration | disallowed domain | 400 |
| TC-023-06 | integration | member role calls | 403 |
| TC-023-07 | component | dialog submit (MSW 201) | toast, list refresh |
| TC-023-08 | e2e | admin adds second seeded user | appears in table |

## Agent hints
1. Tests in `teams/tests/test_add_member.py`; component test `features/settings/AddMemberDialog.test.tsx`.
2. Implement `services.add_member(team, email, role)`; view calls it; dialog uses `useAddMember()`.
- Files: teams/services.py, teams/views.py, teams/urls.py, frontend/src/features/settings/AddMemberDialog.tsx, src/api/useTeam.ts.
- Stop if: `teams.Membership` or `teams.Drive` from US-020 does not exist yet.
- Verify: `cd backend && uv run pytest teams -q`.

## Dependencies
US-022.

## Context pack
- this story; backend/teams/services.py; plan/04-open-questions/open-questions.md (OQ-06, OQ-08)
