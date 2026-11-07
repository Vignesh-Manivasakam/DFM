# EPIC-03 Teams and roles
Product: both

## Goal
Every user belongs to one team with a role. The team has a shared drive and each user has a personal drive. Admins manage members and roles. One permissions module enforces who may do what.

## Scope
In: team, membership and drive models; auto-setup on first login; permissions module; team API and settings page; add member by email; role change; remove; leave with last-admin guard.
Out: email invitations to outsiders (OQ-08), seats purchase and billing (scope §5), several teams per user (OQ-06).

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-020 | Teams, memberships and drives created at first login | READY |
| US-021 | Role permissions module and team API | READY |
| US-022 | Team settings page: members, roles, remove | READY |
| US-023 | Add team member by email | READY |
| US-024 | Leave team with last-admin guard | READY |

## Exit criteria
- Role matrix tests pass for admin, member and billing_admin on every team endpoint.
- A user in team X gets 404 for team Y objects (pattern used by all later epics).
- E2E: an admin adds the second seeded user, changes their role, removes them.

## Runnable milestone
Team page at `/settings/team` shows members and role permissions.
