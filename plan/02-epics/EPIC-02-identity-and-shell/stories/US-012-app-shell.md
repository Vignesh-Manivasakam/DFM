# US-012 App shell: top bar, avatar menu, left rail
Epic: EPIC-02 Identity and shell / Product: both / Status: READY
Suggested model tier: small-ok — layout components with Mantine AppShell.
Size: S

## Story
As a user, I want a consistent frame with navigation, so that I can move between files, drives, shared items, trash and settings.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Top bar: product name on the left, avatar button with initial on the right | EV `authenticated_team_view.png` | OBSERVED | High |
| Avatar menu: Files, Settings, Feedback (Email us, Book a call), Website, Logout | same screenshot | OBSERVED | High |
| Left rail: Team, My drive, Shared, and Trash at the bottom | same screenshot | OBSERVED | High |
| Banner under the top bar ("Free plan: 0 AI credits remaining  Upgrade →") | same screenshot | OBSERVED (billing; out of scope) | High |
| Neutral product name from `VITE_APP_NAME` | OQ-13 | ASSUMED | — |

## Detailed requirements
### UI `frontend/src/components/AppShell.tsx`
- Top bar: app name (`import.meta.env.VITE_APP_NAME`, default "Review Hub") linking to `/drawings`; avatar circle with the user's first initial. Menu: "Files" → `/drawings`, "Settings" → `/settings/profile`, "Logout" (`useLogout`). Leave out the vendor feedback links [ASSUMED]; show a "Help" item only if `VITE_HELP_URL` is set.
- Left rail (icon + label): Team → `/drawings?drive=team`, My drive → `/drawings?drive=personal`, Shared → `/shared` (placeholder "Sharing is not available yet" until EPIC-13), Trash at the bottom → `/drawings/trash`. Highlight the active item from the URL.
- Plan banner: not shown. Add an empty `<ShellBanner />` slot for later quota warnings (US-062).
- Routes inside `RequireAuth` render inside the shell; `/login` doesn't.
- `/drawings` and `/drawings/trash` show headings only until EPIC-04 fills them.

## Acceptance criteria
1. Given I am logged in, then the top bar shows the app name and my initial.
2. When I open the avatar menu, then Files, Settings and Logout appear, and Logout returns me to `/login`.
3. The rail shows Team, My drive, Shared and Trash; each click changes the URL as specified and highlights the item.
4. `/login` renders without the shell.

## Out of scope
File list content (US-032), drive switching logic (US-034), settings pages (US-013).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-012-01 | component | render with me `first_name: "Vera"` | avatar shows "V" |
| TC-012-02 | component | open menu, click Logout (MSW 204) | navigates to /login |
| TC-012-03 | component | at `/drawings?drive=personal` | "My drive" active |
| TC-012-04 | component | click Trash | URL `/drawings/trash` |
| TC-012-05 | e2e | log in, click each rail item | no console errors |

## Agent hints
1. Tests first in `src/components/AppShell.test.tsx`.
2. Build `AppShell.tsx`, `LeftRail.tsx`, `AvatarMenu.tsx`; nest routes in `routes.tsx` under a layout route.
- Files: src/components/AppShell.tsx, LeftRail.tsx, AvatarMenu.tsx, strings.ts; src/routes.tsx.
- Avoid: vendor logo, colours or links.
- Verify: `cd frontend && npm run test -- src/components`, then the full gate.

## Dependencies
US-011.

## Context pack
- this story; evidence/captures/authenticated_team_view.png (layout reference only); frontend/src/routes.tsx
