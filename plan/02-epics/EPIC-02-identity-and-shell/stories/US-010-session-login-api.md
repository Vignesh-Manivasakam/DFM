# US-010 Session login, logout and current user API
Epic: EPIC-02 Identity and shell / Product: both / Status: READY
Suggested model tier: small-ok — standard Django session auth with DRF views.
Size: S

## Story
As a user, I want to log in with email and password and stay logged in, so that I can use the app without re-entering credentials on each page.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Session cookie + CSRF header authentication | P3 §2.1 (`Cookie: sessionid=...`, `X-CSRFToken`) | OBSERVED | High |
| `POST /api/auth/login/ {email, password}`, `POST /api/auth/logout/`, `GET /api/auth/me/` | P2 §2.1; EV perf entries (`/api/auth/me/`) | OBSERVED (paths) | Medium |
| `me` payload fields | EV `authenticated_query_cache_dump.json`, key `me` | OBSERVED | High |
| `GET /api/auth/csrf/` sets the cookie | — | ASSUMED (an SPA needs it) | — |
| Rate limit on failed logins | — | ASSUMED | — |

Observed `me` excerpt. We drop `phone`, `marketing_opt_in`, the impersonation fields and `organization`; `google_linked` becomes `sso_linked`:
```json
{"id": 6173, "username": "user@example.com", "email": "user@example.com", "first_name": "V", "last_name": "M",
 "language": "en", "is_superuser": false, "has_usable_password": false, "google_linked": true,
 "team": {"id": "<uuid>", "name": "a", "plan": "free"}, "role": "admin",
 "email_on_new_review": true, "avatar": "", "onboarding_completed": true}
```

## Detailed requirements
### API (app `accounts`)
- `GET /api/auth/csrf/` → 204, sets the `csrftoken` cookie (`ensure_csrf_cookie`). Public.
- `POST /api/auth/login/` body `{"email","password"}` → 200 with the `me` payload; sets `sessionid`. Wrong credentials, unknown email or inactive user → 400 `{"detail": "Invalid email or password."}` (identical body in all three cases). Email is compared case-insensitively.
- `POST /api/auth/logout/` → 204, session flushed. Requires CSRF.
- `GET /api/auth/me/` → 200 `me` payload; without a session → 403 (DRF default body).
- `team` and `role` are `null` until US-020 adds memberships.
- DRF defaults in settings: `SessionAuthentication`, `IsAuthenticated`.
- Throttle: the 11th failed login for one email within 15 minutes → 429 [ASSUMED]. Use a simple cache counter.
### Data
User fields from data-model.md (User). Add `language`, `email_on_new_review`, `avatar`, `onboarding_completed`, `sso_linked` if US-001 didn't.
### Permissions
Only health, csrf and login are public.

## Acceptance criteria
1. Given a seeded active user, when I POST correct credentials, then I get 200 with my email and a `sessionid` cookie.
2. Given a wrong password, then I get 400 with the generic message and no session cookie.
3. Given a session, when I GET `/api/auth/me/`, then I get 200 with the observed field names (minus the excluded ones).
4. Given no session, `/api/auth/me/` returns 403.
5. Given a session, when I POST logout with the CSRF header, then I get 204 and `/me/` returns 403 afterwards.
6. Given CSRF enforcement, a logout POST without the token returns 403.

## Out of scope
Login page (US-011), SSO (US-014), password reset, registration.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-010-01 | integration | login, correct credentials | 200, payload keys exactly the specified set |
| TC-010-02 | integration | wrong password; unknown email | 400, identical body |
| TC-010-03 | integration | login as `USER@EXAMPLE.COM` | 200 |
| TC-010-04 | integration | inactive user | 400 |
| TC-010-05 | integration | me without session | 403 |
| TC-010-06 | integration | logout, then me | 204, then 403 |
| TC-010-07 | integration | `APIClient(enforce_csrf_checks=True)`, logout without token | 403 |
| TC-010-08 | integration | 11 failed logins | the 11th returns 429 |
| TC-010-09 | unit | serialized payload | no `password`, no `phone` |

## Agent hints
1. Write the tests in `backend/accounts/tests/test_auth.py`; run them and confirm they fail.
2. `accounts/serializers.py`: `MeSerializer` with the exact field list; `team`/`role` as `SerializerMethodField` returning `None` for now.
3. `accounts/views.py`: `CsrfView`, `LoginView` (`authenticate` + `login`), `LogoutView`, `MeView`.
4. `accounts/urls.py`, included under `api/auth/` in `config/urls.py`; DRF defaults in `config/settings.py`.
- Files: accounts/serializers.py, accounts/views.py, accounts/urls.py, config/settings.py, accounts/tests/test_auth.py.
- Pattern: this is the first API pattern other stories copy. Keep it plain.
- Avoid: token or JWT auth; different errors for unknown email vs wrong password; disabling CSRF.
- Verify: `cd backend && uv run pytest accounts/tests/test_auth.py -q`, then the full gate (CLAUDE.md §5).
- Stop if: the US-001 User model doesn't use email as username. Log an OQ; don't change the model after migrations exist.

## Dependencies
US-001, US-003.

## Context pack
- this story; plan/01-architecture/data-model.md (User); plan/01-architecture/api-catalogue.md (Platform); backend/accounts/models.py
