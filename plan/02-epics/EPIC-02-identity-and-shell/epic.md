# EPIC-02 Identity and app shell
Product: both

## Goal
Users can log in with a session, stay logged in, see the app shell (top bar, avatar menu, left rail) and edit their profile in a settings area.

## Scope
In: session login/logout/me API, login page, auth guard, CSRF-aware API client, app shell, settings layout, profile page. SSO once OQ-02 is answered.
Out: Google sign-in, registration and marketing pages (scope §5), team pages (EPIC-03).

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-010 | Session login, logout and current user API | READY |
| US-011 | Login page, auth guard and CSRF-aware API client | READY |
| US-012 | App shell: top bar, avatar menu, left rail | READY |
| US-013 | Settings layout and profile page | READY |
| US-014 | Organisation single sign-on | DECISION-NEEDED (OQ-02) |

## Exit criteria
- The seeded user logs in through the UI, sees the shell, edits first and last name, and logs out (Playwright `e2e/auth.spec.ts`).
- Without a session, any app route redirects to `/login`, and any `/api/` call except health, csrf and login returns 403.

## Runnable milestone
M1: log in, see the shell and settings.
