# US-013 Settings layout and profile page
Epic: EPIC-02 Identity and shell / Product: both / Status: READY
Suggested model tier: small-ok — a nav layout and one form.
Size: M

## Story
As a user, I want a settings area with my profile, so that I can change my name, language and email preference.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Settings nav: "Back to Files"; ACCOUNT: Profile; ORGANIZATION: Team, Subscription; AI REVIEW: Review profiles, Reference library; AUTODRAFT: Autodraft profiles; TEAM REVIEW: Checklists | EV `authenticated_settings_all_tabs.json` (page text) | OBSERVED | High |
| Vendor uses top-level routes (`/profile`, `/team`, ...) | same file; E §1.2 | OBSERVED | High |
| Profile page content (name, linked sign-in, email notifications, password, deletion) | E §1.2 (no raw capture of /profile) | INFERRED | Low |
| `PATCH /api/auth/profile/` | P2 §2.1 | OBSERVED (path) | Medium |
| Fields `first_name, last_name, language, email_on_new_review` | EV `me` payload | OBSERVED | High |

## Detailed requirements
### Routes (ours, nested under `/settings/` [ASSUMED])
`/settings/profile` (this story), `/settings/team` (US-022), `/settings/usage` (US-063), `/settings/review-profiles` (US-081), `/settings/reference-library` (US-084), `/settings/checklists` (US-092). No Autodraft profiles (EPIC-16 deferred).
### Layout `features/settings/SettingsLayout.tsx`
Left nav: "Back to files" on top; groups ACCOUNT (Profile), ORGANIZATION (Team, Usage), AI REVIEW (Review profiles, Reference library), TEAM REVIEW (Checklists). Pages not yet built show a "Coming soon" placeholder.
### API
`PATCH /api/auth/profile/` with any of `first_name` (≤150), `last_name` (≤150), `language` (only `"en"` for now, OQ-12), `email_on_new_review` (bool) → 200 `me` payload. Sending `email` → 400 [ASSUMED]. Other unknown fields are ignored.
### Profile page
Form: First name, Last name, Language (select, English only), switch "Email me when a new review is posted", Save. States: loading skeleton; saving (spinner on button); success toast "Saved"; inline error. Email shown read-only, with a "Signed in with SSO" badge when `sso_linked`. No password change or account deletion in v1 [ASSUMED].

## Acceptance criteria
1. Given I open `/settings/profile`, then the form shows my current values.
2. When I change my first name and save, then `me` updates and the avatar initial changes.
3. Given a 151-character last name, then the API returns 400 and the form shows the error.
4. The nav shows the groups above, and "Back to files" goes to `/drawings`.
5. A PATCH containing `email` returns 400.

## Out of scope
Team, usage, profiles and checklists pages; password change; avatar upload.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-013-01 | integration | PATCH first_name | 200, persisted |
| TC-013-02 | integration | 151-char last_name | 400 |
| TC-013-03 | integration | PATCH with `email` | 400 |
| TC-013-04 | integration | no session | 403 |
| TC-013-05 | component | edit + Save (MSW) | toast shown; `["me"]` invalidated |
| TC-013-06 | component | layout renders | groups and links present |

## Agent hints
1. Backend tests in `accounts/tests/test_profile.py`; frontend tests in `features/settings/ProfilePage.test.tsx`.
2. Add `ProfileSerializer` + `ProfileView` (PATCH); build the layout and the page; add routes.
- Files: backend/accounts/views.py, serializers.py, urls.py; frontend/src/features/settings/SettingsLayout.tsx, ProfilePage.tsx (+ routes.tsx).
- Verify: `cd backend && uv run pytest accounts -q`; `cd frontend && npm run test -- src/features/settings`.
- Stop if: you need fields not in data-model.md. Log an OQ.

## Dependencies
US-012.

## Context pack
- this story; plan/01-architecture/data-model.md (User); backend/accounts/views.py
