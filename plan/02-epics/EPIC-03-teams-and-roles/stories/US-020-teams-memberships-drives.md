# US-020 Teams, memberships and drives created at first login
Epic: EPIC-03 Teams and roles / Product: both / Status: READY
Suggested model tier: small-ok — three models, one service function, one list endpoint.
Size: M

## Story
As a new user, I want a team and drives to exist when I first log in, so that I can start uploading files immediately.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Team fields `id, name, created_at, updated_at, member_count` | EV `authenticated_team_state.json` | OBSERVED | High |
| Membership `id, team, user, role, created_at` | same | OBSERVED | High |
| Roles admin, member, billing_admin | EV settings Team tab text | OBSERVED | High |
| Drives: kind `team` (named after the team) and `personal` ("My drive"), with per-user `role`, `member_count` | EV query `drives` | OBSERVED | High |
| New user's team created at sign-up; creator is admin | EV team `created_at` = user's reset event time; single admin member | INFERRED | Medium |
| One team per user | EV `user.team` is a single object; OQ-06 | INFERRED / PROVISIONAL | Medium |

Reference capture & internal schema (captured vendor JSON omitted):
- Raw capture: `evidence/authenticated_query_cache_dump.json` (`queryKey: ["drives"]`)
- Internal schema: `plan/01-architecture/data-model.md` (`Drive`) and `plan/01-architecture/api-catalogue.md` (`Teams, drives, folders` -> `GET /api/drives/`)

## Detailed requirements
### Data (app `teams`)
- `Team(id uuid, name ≤100, created_at, updated_at)`.
- `Membership(id uuid, team FK, user OneToOne, role choices admin|member|billing_admin, created_at)`. OneToOne on user enforces one team per user (OQ-06).
- `Drive(id uuid, team FK, kind team|personal, name, owner FK User null)`. Constraints: one `team` drive per team; one `personal` drive per user.
### Service `teams/services.py`
`ensure_team_for(user)`: if the user has no membership, create Team named `"<first_name or email local part>'s team"`, Membership(role=admin), the team drive (name = team name) and the personal drive ("My drive"). If the user has a membership but no personal drive, create it. Idempotent. Called after login (US-010 view) and in `seed_dev`.
Users added to an existing team (US-023) get only a personal drive.
### API
- `GET /api/drives/` → list as observed. `role`: `owner` for the user's personal drive; for the team drive `owner` if admin, else `editor` [ASSUMED]. `external: false`, `externals: []` always (not used in v1). `member_count`: team members for the team drive, 0 for personal (OBSERVED values).
- `/api/auth/me/` now fills `team {id, name, plan:"internal"}` and `role`.
### Permissions
Authenticated users only; a billing_admin still sees drives (but can't open files, US-021).

## Acceptance criteria
1. Given a user with no membership, when they log in, then exactly one team, one admin membership, one team drive and one personal drive exist.
2. Logging in again creates nothing new.
3. `GET /api/drives/` returns two drives with the observed field names.
4. `/me` shows `team.id`, `team.name` and `role: "admin"`.
5. A second membership for the same user is rejected by the database.

## Out of scope
Team API and page (US-021, US-022); folders (US-033).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-020-01 | unit | `ensure_team_for(new_user)` | 1 team, 1 admin membership, 2 drives |
| TC-020-02 | unit | call twice | counts unchanged |
| TC-020-03 | unit | member user without personal drive | personal drive created, no new team |
| TC-020-04 | integration | login then GET /api/drives/ | 2 items, keys as observed |
| TC-020-05 | integration | GET /me after login | role admin, team filled |
| TC-020-06 | unit | create second Membership for same user | IntegrityError |

## Agent hints
1. Tests in `teams/tests/test_setup.py` and `teams/tests/test_drives_api.py`.
2. Create app `teams` (models, migration), `services.ensure_team_for`, `DriveViewSet` (list only); call the service from the login view and from `seed_dev`.
- Files: teams/models.py, teams/services.py, teams/views.py, teams/urls.py, accounts/views.py (one call).
- Avoid: signals for setup (explicit call is easier to test).
- Verify: `cd backend && uv run pytest teams accounts -q`; migration check.

## Dependencies
US-010.

## Context pack
- this story; plan/01-architecture/data-model.md (Team, Membership, Drive)
