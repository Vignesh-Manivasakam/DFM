# US-020 Teams, memberships and drives created at first login
Epic: EPIC-03 Teams and roles / Product: both / Status: DONE (2026-12-02 — AC 3 corrected to match D-40)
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
- `Membership(id uuid, team FK, user FK, role choices admin|member|billing_admin, created_at)` with `UniqueConstraint(fields=["team", "user"])` (instead of a `OneToOneField` so multi-team workspaces can be enabled later without breaking migrations, per `D-28`/`D-40`). Helper `get_active_team(user)` returns the user's current team.
- `Drive(id uuid, team FK, kind team|personal, name, owner FK User null)`. Constraints: one `team` drive per team; one `personal` drive per `(team, owner)`.
### Service `teams/services.py`
- `ensure_default_team(admin_user=None)`: creates/fetches the single default `Team` (named `settings.DEFAULT_TEAM_NAME`, default `"Engineering"`) and its shared `Drive(kind="team", name=team.name)`. When `admin_user` is provided (e.g. by `seed_dev`), ensures an `admin` `Membership` for that user.
- `ensure_user_workspace(user, default_role="member")`: if `user` has no `Membership`, joins them to the default team with `default_role` (`"member"` per `D-40`; only the seeded admin via `seed_dev` receives `"admin"`) and creates their personal `Drive(kind="personal", name="My drive", owner=user)`. Idempotent. Called after login (`US-010` view) and in `seed_dev`.
- Users added via `US-023` also receive a personal drive if missing.
### API
- `GET /api/drives/` → list per `api-catalogue.md` (`GET /api/drives/`). `role`: `owner` for the user's personal drive; for the team drive `owner` if admin, else `editor` [ASSUMED]. `external: false`, `externals: []` always (not used in v1). `member_count`: team members for the team drive, 0 for personal (OBSERVED values).
- `/api/auth/me/` now fills `team {id, name, plan:"internal"}` and `role`.
### Permissions
Authenticated users only; a billing_admin still sees drives (but can't open files, US-021).

## Acceptance criteria
1. Given a seeded default team with an admin, when two new users log in, both join the **same** default team (`Team.objects.count() == 1`) with `role: "member"` and each gets their own personal drive.
2. Logging in again creates nothing new (idempotent).
3. Ordinary users logging in always receive `role: "member"` (even if no admin exists on the default team yet); only the seeded admin (`seed_dev`) receives `role: "admin"` per `D-40`.
4. `GET /api/drives/` returns two drives (`team` + personal `"My drive"`) with the expected keys.
5. `/me` shows populated `team.id`, `team.name`, and `role`.
6. A duplicate `(team, user)` membership is rejected by the database.

## Out of scope
Team API and page (US-021, US-022); folders (US-033); multi-team switching UI (`D-40`).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-020-01 | unit | `ensure_user_workspace(user1)` + `ensure_user_workspace(user2)` after `ensure_default_team(admin)` | 1 team total, both `role="member"`, 2 personal drives |
| TC-020-02 | unit | call `ensure_user_workspace` twice | counts unchanged |
| TC-020-03 | unit | `ensure_user_workspace(user)` when default team has no admin yet | user gets `role="member"` + personal drive (only seeded admin gets `"admin"`, per `D-40`) |
| TC-020-04 | integration | login then GET /api/drives/ | 2 items (`team` + personal), role & counts accurate |
| TC-020-05 | integration | GET /me after login | `team` and `role` populated |
| TC-020-06 | unit | create second Membership for same `(team, user)` | IntegrityError |

## Agent hints
1. Tests in `teams/tests/test_setup.py` and `teams/tests/test_drives_api.py`.
2. Create app `teams` (models, migration), `services.ensure_default_team`, `services.ensure_user_workspace`, `DriveViewSet` (list only); call the service from the login view (`US-010`) and from `seed_dev` (`US-005`).
- Files: teams/models.py, teams/services.py, teams/views.py, teams/urls.py, accounts/views.py, accounts/management/commands/seed_dev.py.
- Avoid: signals for setup (explicit call is easier to test).
- Verify: `cd backend && uv run pytest teams accounts -q`; migration check.

## Dependencies
US-010.

## Context pack
- this story; plan/01-architecture/data-model.md (Team, Membership, Drive)
