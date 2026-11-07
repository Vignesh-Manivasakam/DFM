# US-021 Role permissions module and team API
Epic: EPIC-03 Teams and roles / Product: both / Status: READY
Suggested model tier: frontier-recommended — this module is copied by every later story; mistakes spread.
Size: M

## Story
As an admin, I want roles enforced consistently, so that members work on files, billing admins manage usage only, and only admins manage the team.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Role permissions: ADMIN = manage team members, manage billing & subscription, work on files; MEMBER = work on files only; BILLING ADMIN = manage billing, cannot manage team, **cannot work on files** | EV settings Team tab text ("Role Permissions") | OBSERVED | High |
| `GET /api/team/` payload | EV `authenticated_team_state.json` | OBSERVED | High |
| Per-member flags `can_manage_billing`, `can_work_on_drawings` | same | OBSERVED | High |

Observed `/api/team/` (trimmed; we drop country, VAT and billing-address fields, `plan` is fixed `"internal"`, `api_eligible` dropped):
```json
{"team": {"id":"<uuid>","name":"a","created_at":"...","updated_at":"...","member_count":1},
 "members": [{"id":"<uuid>","user":{"id":6173,"email":"...","first_name":"V","last_name":"M"},
              "role":"admin","created_at":"...","can_manage_billing":true,"can_work_on_drawings":true}],
 "invites": [], "current_user_role": "admin", "can_manage_team": true,
 "can_leave_team": false, "cannot_leave_reason": "SOLO_USER",
 "seats": {"total":1,"used":1,"pending":0,"available":0}, "plan": "free"}
```

## Detailed requirements
### Module `teams/permissions.py` (the only place with role logic)
- `role_of(user) -> str | None`, `team_of(user) -> Team | None`.
- Capability functions: `can_manage_team(user)` (admin), `can_manage_billing(user)` (admin, billing_admin), `can_work_on_files(user)` (admin, member).
- DRF classes: `IsTeamMember`, `CanManageTeam`, `CanManageBilling`, `CanWorkOnFiles`.
- Helper `scope_to_team(queryset, user, team_field="team")` that filters by the user's team. Objects outside the team → `Http404`.
### API `GET /api/team/`
Shape above. `invites`: always `[]` in v1 (A-16). `seats`: `total = used = member count`, `pending = 0`, `available = 0` (no seat purchase) [ASSUMED]. `can_leave_team` / `cannot_leave_reason` per US-024 rules (`"SOLO_USER"` when the user is the only member; `"LAST_ADMIN"` when the only admin among several [ASSUMED code]).
`PATCH /api/team/ {name}` (1–100 chars) → admin only.
### Permissions table (tests must cover all cells)
| Action | admin | member | billing_admin |
|---|---|---|---|
| GET /api/team/ | ✓ | ✓ | ✓ |
| PATCH /api/team/ | ✓ | 403 | 403 |
| file endpoints (later stories) | ✓ | ✓ | 403 |
| usage endpoint (US-061) | ✓ | ✓ (read) | ✓ |

## Acceptance criteria
1. Given each role, `GET /api/team/` returns 200 with `current_user_role` equal to that role.
2. Given a member or billing_admin, `PATCH /api/team/` returns 403; an admin gets 200.
3. Given a solo admin, `can_leave_team` is false and `cannot_leave_reason` is `"SOLO_USER"`.
4. `scope_to_team` returns only the user's team rows; a view using it returns 404 for another team's id.
5. No role string comparison exists outside `teams/permissions.py` (checked by a grep test).

## Out of scope
Team page UI (US-022); adding members (US-023).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-021-01 | unit | capability functions × 3 roles | matches table |
| TC-021-02 | integration | GET /api/team/ as each role | 200, flags correct per member |
| TC-021-03 | integration | PATCH name as member / billing_admin / admin | 403 / 403 / 200 |
| TC-021-04 | integration | PATCH name "" or 101 chars | 400 |
| TC-021-05 | unit | `scope_to_team` with two teams | only own rows |
| TC-021-06 | unit | grep `"billing_admin"` in apps except teams | not found |

## Agent hints
1. Tests in `teams/tests/test_permissions.py`, `teams/tests/test_team_api.py`.
2. Write `permissions.py` first, then `TeamView` (GET/PATCH) with a serializer that builds the observed shape.
- Files: teams/permissions.py, teams/serializers.py, teams/views.py, teams/urls.py, teams/tests/.
- Pattern later stories copy: `permission_classes = [IsTeamMember, CanWorkOnFiles]` + `scope_to_team`.
- Avoid: returning 403 for another team's objects (must be 404).
- Verify: `cd backend && uv run pytest teams -q`.

## Dependencies
US-020.

## Context pack
- this story; plan/01-architecture/architecture.md §3 rules 4–5; backend/teams/models.py
