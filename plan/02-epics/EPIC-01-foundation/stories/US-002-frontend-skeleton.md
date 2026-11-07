# US-002 Frontend skeleton showing API health
Epic: EPIC-01 Foundation / Product: both / Status: READY
Suggested model tier: small-ok — Vite template plus one hook and one component.
Size: S

## Story
As a developer, I want a React + TypeScript SPA that calls the API through a dev proxy, so that later UI stories have a working base with tests.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| React 18 + TS + Vite, TanStack Query, Mantine, React Router | tech-stack.md DR-02 | ASSUMED (decision) | High |
| Polling via TanStack Query | P1 §3.10, P3 §1.1 | OBSERVED (vendor pattern) | High |
| Health endpoint | api-catalogue.md | ASSUMED | High |

## Detailed requirements
### Setup
- `frontend/` created with `npm create vite@latest frontend -- --template react-ts`.
- Dependencies: `react-router-dom`, `@tanstack/react-query`, `@mantine/core`, `@mantine/hooks`; dev: `vitest`, `jsdom`, `@testing-library/react`, `@testing-library/jest-dom`, `@testing-library/user-event`, `msw`.
- `vite.config.ts`: dev server port 5173; proxy `/api` → `http://localhost:8000`; Vitest `environment: "jsdom"`, `setupFiles: "src/test/setup.ts"`.
- `package.json` scripts: `dev`, `build`, `test` (`vitest run`), `test:watch`.
### Code
- `src/main.tsx`: wraps `<App/>` in `MantineProvider`, `QueryClientProvider`, `BrowserRouter`.
- `src/api/client.ts`: `apiGet<T>(path)` using `fetch(path, {credentials: "same-origin"})`; throws `ApiError {status, detail}` on non-2xx (reads `{"detail": ...}`). [ASSUMED; error shape OBSERVED EV `{"detail": "..."}`]
- `src/api/useHealth.ts`: `useQuery({queryKey:["health"], queryFn: () => apiGet("/api/health/")})`.
- `src/App.tsx`: shows the title from `src/features/home/strings.ts` (`APP_TITLE = "Engineering Review"`, ASSUMED, OQ-13) and "API: ok" / "API: unavailable" / "Checking API…".
- `src/test/setup.ts`: jest-dom matchers; MSW server with handlers in `src/test/handlers.ts`; `server.listen()/resetHandlers()/close()`.
### UI states
loading: "Checking API…" · success: "API: ok" · error: "API: unavailable".

## Acceptance criteria
1. Given the backend runs on :8000, when I run `npm run dev` and open :5173, then the page shows "API: ok".
2. Given the backend is stopped, when I load the page, then it shows "API: unavailable".
3. `npm run test` passes with no network access.
4. `npm run build` produces `frontend/dist/` without type errors.

## Out of scope
Login, routing beyond `/`, the app shell (US-012), lint config (US-004).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-002-01 | component | MSW returns `{"status":"ok","db":true}` | text "API: ok" appears |
| TC-002-02 | component | MSW returns 503 | text "API: unavailable" |
| TC-002-03 | component | initial render before response | text "Checking API…" |
| TC-002-04 | unit | `apiGet` with 404 `{"detail":"x"}` | throws `ApiError` with `status 404`, `detail "x"` |

## Agent hints
1. Create the Vite app; install dependencies.
2. Write `src/test/setup.ts`, `src/test/handlers.ts`, then `src/App.test.tsx` (TC-002-01..03) and `src/api/client.test.ts` (TC-002-04); see them fail.
3. Implement `client.ts`, `useHealth.ts`, `App.tsx`, `main.tsx`.
- Files: `frontend/vite.config.ts`, `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/api/client.ts`, `frontend/src/api/useHealth.ts` (+ tests, setup).
- Avoid: axios (use fetch); Next.js; global state libraries; Chakra (DR-02).
- Tests must wrap components in a fresh `QueryClient` with `retry: false`.
- Verify: `cd frontend && npm run test && npm run build`

## Dependencies
- Stories: US-001
- Data or decisions: none

## Context pack
- this story file
- plan/01-architecture/architecture.md §5, §6
