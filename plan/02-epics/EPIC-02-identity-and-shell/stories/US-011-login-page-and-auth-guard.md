# US-011 Login page, auth guard and CSRF-aware API client
Epic: EPIC-02 Identity and shell / Product: both / Status: READY
Suggested model tier: small-ok — a form, a fetch wrapper and a route guard.
Size: S

## Story
As a user, I want a login page, and to be sent there when my session is missing, so that I can reach the app securely.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| CSRF token sent as `X-CSRFToken` on unsafe requests | P3 §2.1 | OBSERVED | High |
| TanStack Query for server state | P1 §3.1; DR-02 | OBSERVED (vendor) / plan decision | — |
| Login form layout, route `/login` | — | ASSUMED (vendor login page not captured) | — |

## Detailed requirements
### API client `frontend/src/api/client.ts`
- `apiFetch(path, {method, body, formData})`: same-origin, `credentials: "include"`, JSON by default. For POST/PUT/PATCH/DELETE it reads the `csrftoken` cookie and sets `X-CSRFToken`.
- Non-2xx → throws `ApiError {status, detail}`. `detail` = `body.detail`, else the first field error, else `"Request failed"`.
### Hooks `frontend/src/api/useAuth.ts`
`useMe()` (key `["me"]`, `retry: false`), `useLogin()`, `useLogout()` (on success: clear the query cache, go to `/login`). App start calls `GET /api/auth/csrf/` once.
### UI
- Route `/login`: email, password, "Log in" button. Loading: spinner, button disabled. Error: the `detail` text inline. Success: go to `?next=` or `/drawings`.
- `RequireAuth` wrapper: while `useMe` loads, show a centred loader; on 403, redirect to `/login?next=<current path>`.
- Strings in `features/auth/strings.ts`.

## Acceptance criteria
1. Given no session, when I open `/drawings`, then I land on `/login?next=%2Fdrawings`.
2. Given correct credentials, when I submit, then I am taken to `/drawings`.
3. Given wrong credentials, then the server's message shows and the fields keep their values.
4. Every unsafe request carries `X-CSRFToken` equal to the cookie value.
5. Logout clears cached data and returns to `/login`.

## Out of scope
Shell layout (US-012), SSO button (US-014), password reset.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-011-01 | unit | `apiFetch` POST with cookie `csrftoken=abc` | header `X-CSRFToken: abc` |
| TC-011-02 | unit | GET request | no CSRF header |
| TC-011-03 | unit | 400 `{"detail":"x"}` | ApiError(400, "x") |
| TC-011-04 | unit | 400 `{"email":["bad"]}` | detail "bad" |
| TC-011-05 | component | MSW me → 403, render `/drawings` | redirected to `/login?next=/drawings` |
| TC-011-06 | component | login success (MSW) | navigates to `next` |
| TC-011-07 | component | login 400 | error shown |
| TC-011-08 | e2e | seeded user logs in, then out | lands on /drawings, then /login |

## Agent hints
1. Write tests first: `src/api/client.test.ts`, `src/features/auth/LoginPage.test.tsx`.
2. Implement `client.ts`, `useAuth.ts`, `LoginPage.tsx`, `RequireAuth.tsx`; wire them in `routes.tsx`.
- Files: src/api/client.ts, src/api/useAuth.ts, src/features/auth/LoginPage.tsx, src/features/auth/RequireAuth.tsx, src/routes.tsx.
- Avoid: tokens in localStorage; adding axios (fetch is enough).
- Verify: `cd frontend && npm run test -- src/api src/features/auth`; `npx playwright test e2e/auth.spec.ts`.

## Dependencies
US-002, US-010.

## Context pack
- this story; plan/01-architecture/architecture.md §3, §6; frontend/src/routes.tsx
