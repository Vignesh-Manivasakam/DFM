# US-014 Organisation single sign-on
Epic: EPIC-02 Identity and shell / Product: both / Status: DECISION-NEEDED (OQ-02)
Suggested model tier: frontier-recommended — identity-provider details vary and mistakes are security-relevant.
Size: M

## Story
As an employee, I want to log in with my organisation account, so that I don't need a separate password.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor offers SSO/SAML only on the Enterprise tier | P1 §2.11 | OBSERVED (pricing page) | Medium |
| Vendor login uses Google OAuth (`google_linked: true`, `has_usable_password: false`) | EV `me` payload | OBSERVED | High |
| Organisation identity provider and protocol | — | ASSUMED (OIDC, likely Entra ID) | — |

## Decision needed (OQ-02): what changes per option
| Option | Implementation | Files |
|---|---|---|
| (a) OIDC (recommended) | `mozilla-django-oidc`; `/api/auth/sso/login/` and `/api/auth/sso/callback/`; create the user on first login from `email`, `given_name`, `family_name` claims; `sso_linked=True`; unusable password | accounts/auth_backends.py, config/settings.py, accounts/urls.py, LoginPage button "Sign in with organisation account" |
| (b) SAML | `django-allauth` SAML provider; same user mapping | same files, different library |
| (c) Kerberos via reverse proxy | trust `REMOTE_USER` from the proxy only (`RemoteUserMiddleware`); no login page | config/settings.py; deployment notes in US-132 |
| (d) Local accounts only | no work; close the story | — |

## Requirements known regardless of option
- Configuration only through env vars (option a: `OIDC_RP_CLIENT_ID`, `OIDC_RP_CLIENT_SECRET`, `OIDC_OP_AUTHORIZATION_ENDPOINT`, `OIDC_OP_TOKEN_ENDPOINT`, `OIDC_OP_USER_ENDPOINT`, `OIDC_OP_JWKS_ENDPOINT`).
- Local login (US-010) stays available when `ALLOW_LOCAL_LOGIN=true` (dev/test default true, production default false).
- First SSO login triggers the same team setup as US-020.

## Acceptance criteria (option a)
1. Given the IdP login succeeds, when the callback returns, then a session exists and `/me` shows `sso_linked: true`.
2. Given an email not seen before, then a user is created with names from the claims.
3. Given `ALLOW_LOCAL_LOGIN=false`, then `POST /api/auth/login/` returns 403.

## Out of scope
SCIM provisioning; mapping IdP groups to roles.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-014-01 | integration | mocked OIDC callback with claims | user created, session set |
| TC-014-02 | integration | callback for an existing email | no duplicate user |
| TC-014-03 | integration | local login disabled | 403 |
| TC-014-04 | manual | real IdP test tenant | login works end to end |

## Agent hints
- Don't start until OQ-02 is answered in `decisions-log.md`; then implement the matching row only.
- Never commit client secrets; mock the token endpoint in tests.
- Verify: `cd backend && uv run pytest accounts/tests/test_sso.py -q`.

## Dependencies
US-010; decision OQ-02.

## Context pack
- this story; plan/04-open-questions/open-questions.md (OQ-02); backend/accounts/
