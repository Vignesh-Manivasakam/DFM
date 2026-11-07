# US-133 Security and permission test sweep
Epic: EPIC-14 Operations / Product: both / Status: READY
Suggested model tier: frontier-recommended — must reason across all endpoints.
Size: M

## Story
As the product owner, I want an automated sweep proving that no endpoint leaks data across teams or roles, so that the app is safe to pilot.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Roles and capabilities | EV team page text; US-021 table | OBSERVED | High |
| Another team's object → 404; wrong role → 403 | architecture.md §3 | plan decision | — |

## Detailed requirements
`backend/tests/test_permission_sweep.py`, parametrised over **every** route in `config.urls` (collected with `django.urls.get_resolver` so new routes are included automatically):
1. **Unauthenticated:** every `/api/` route except health, csrf, login → 403 (or 401).
2. **Cross-team:** two teams with full fixtures (drawing, version, comment, reply, run, profile, reference doc, checklist, folder, drive); for each detail/action route, user of team A on team B's ids → 404; list routes never contain team B ids.
3. **Role matrix:** billing_admin → 403 on all file, comment, review, profile, reference and checklist routes; 200 on team GET and usage. Member → 403 on team admin routes.
4. **Personal drive:** teammate (including admin) → 404 on another user's personal files.
5. **Mass assignment:** POST/PATCH bodies with `source`, `status`, `created_by`, `ai_*`, `team` fields are ignored or rejected.
6. **Uploads:** wrong magic bytes, oversize, path traversal names (`../../x.pdf`) → 400 and stored names are sanitised.
7. **CSRF:** unsafe methods without the token → 403 (with `enforce_csrf_checks=True`).
8. **Headers:** responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (DRF/Django defaults on).
A table in the test file maps each route to the expected status per actor; any route missing from the table fails the test ("unclassified route").
Also run `uv run pip-audit` and `npm audit --omit=dev`, recording results in `plan/03-testing/` notes (not failing the build on low severity).

## Acceptance criteria
1. Every API route is classified; adding an unclassified route fails the sweep.
2. All cross-team checks return 404 and lists contain no foreign ids.
3. The role matrix holds for billing_admin and member.
4. Dependency audit has no high/critical issues, or they are logged as open questions.

## Out of scope
External penetration testing.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-133-01 | integration | unauthenticated sweep | 403/401 everywhere except public |
| TC-133-02 | integration | cross-team sweep | 404 |
| TC-133-03 | integration | role matrix | per table |
| TC-133-04 | integration | mass assignment cases | ignored/400 |
| TC-133-05 | integration | upload abuse cases | 400, safe names |
| TC-133-06 | integration | unclassified route check | fails when a route is missing |

## Agent hints
- Files: backend/tests/test_permission_sweep.py, backend/tests/sweep_fixtures.py, backend/tests/sweep_table.py.
- If a check fails, fix it only if the fix is inside `teams/permissions.py` or a one-line scoping change; otherwise log an OQ and mark the case `xfail` with the OQ id.
- Verify: `cd backend && uv run pytest tests/test_permission_sweep.py -q`.

## Dependencies
US-035, US-056, US-073, US-081, US-112 (re-run after later epics).

## Context pack
- this story; backend/teams/permissions.py; backend/config/urls.py
