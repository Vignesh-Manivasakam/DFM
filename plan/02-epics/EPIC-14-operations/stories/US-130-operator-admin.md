# US-130 Operator admin
Epic: EPIC-14 Operations / Product: both / Status: READY
Suggested model tier: small-ok — Django admin registrations.
Size: S

## Story
As an operator, I want an admin area to inspect users, teams, files and AI runs, so that I can support users and fix data issues.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor has internal admin/user-list and eval pages | P2 §1 (chunk names) | OBSERVED (names only; staff-only) | Low |
| Use Django admin for our operator tooling | tech-stack DR-01 | plan decision | — |

## Detailed requirements
- Django admin at `/ops/` (not `/admin/`, to avoid clashing with SPA routes), staff users only (`is_staff`).
- Register: User (search email, filter active/staff, action "set unusable password"), Team (inline memberships), Membership, Drive, Folder, ReviewFile (search name, filter kind, deleted), Version (read-only file fields, status fields editable), Comment (search text, filter source/status), AIReviewRun (list: kind, status, model, tokens, duration, created; filter status/kind; read-only `results` pretty-printed; action "mark failed"), UsageEvent (read-only), ReviewProfile, ReferenceDocument, Checklist.
- No AI prompt or key settings in admin.
- `createsuperuser` documented in README; seed_dev creates no staff user unless `DEV_SEED_STAFF=true`.
- SPA routing must not swallow `/ops/` (production profile US-132 routes it to Django).

## Acceptance criteria
1. A staff user can log in at `/ops/` and see all registered models.
2. A non-staff user is redirected to the admin login.
3. The "mark failed" action sets selected runs to failed with error "Marked failed by operator."
4. AIReviewRun `results` is read-only.

## Out of scope
Custom dashboards; impersonation.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-130-01 | integration | staff GET /ops/ | 200 |
| TC-130-02 | integration | non-staff GET /ops/ | 302 to login |
| TC-130-03 | integration | changelist pages for each model | 200 |
| TC-130-04 | integration | mark failed action | status failed |

## Agent hints
- Files: backend/*/admin.py (accounts, teams, files, comments, ai, usage, profiles, reviews), backend/config/urls.py.
- Pattern: one `admin.py` per app; keep list_display short.
- Verify: `cd backend && uv run pytest core/tests/test_admin.py -q` (smoke test looping over registered models).

## Dependencies
US-060, US-021.

## Context pack
- this story; backend/config/urls.py; models of each app
