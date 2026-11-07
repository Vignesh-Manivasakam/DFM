# US-063 Usage page
Epic: EPIC-07 AI runs and usage / Product: both / Status: READY
Suggested model tier: small-ok — a read-only table page.
Size: S

## Story
As a team admin or billing admin, I want a page showing AI usage this month and its history, so that I can track consumption.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Vendor Subscription page: "AI Credits 0 / 0 credits used, 0 remaining, Shared pool for all team members, Resets on December 6, 2026"; "AI Usage History" table with Date, User, Drawing, Credits, Usage; reset row "Credits reset — 0 available" | EV settings Subscription tab text; screenshot `authenticated_settings_subscription_tab.png` | OBSERVED | High |
| Vendor route `/subscription` | EV | OBSERVED | High |
| Our route `/settings/usage`; no plan or upgrade parts | DR-18; scope §5 | plan decision | — |

## Detailed requirements
Route `/settings/usage` (nav "Usage" under ORGANIZATION, US-013).
- Summary card: "AI credits used this month: <credits_used>"; if a quota exists (US-062), "<used> / <included> used, <remaining> remaining"; "Shared by everyone in your team"; "Resets on <current_period_end date>".
- History table: Date (local date + time), User, File ("<drawing_name> v<version_number>"), Credits (negative values shown as "−10 (refund)"), Period total (`period_usage`). Reset events as a full-width row "Credits reset".
- "Load more" when a next page exists.
- States: loading skeleton; empty "No AI usage yet."; error alert with retry.
- No plan, renewal, upgrade or billing UI.
- Visible to all roles (members read-only, same as admins).

## Acceptance criteria
1. Given 3 usage events and 1 reset, the table shows 4 rows in API order.
2. The summary shows the period's credits used and the reset date.
3. With no events, the empty message shows.
4. A refund event shows a negative value with "(refund)".

## Out of scope
Charts; export to CSV.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-063-01 | component | MSW observed-shaped payload | 4 rows, reset row text |
| TC-063-02 | component | empty events | empty message |
| TC-063-03 | component | credits −10 | "−10 (refund)" |
| TC-063-04 | component | MSW 500 | error with retry |

## Agent hints
1. Component tests in `features/settings/UsagePage.test.tsx` using the observed JSON as the MSW fixture.
2. `useAiUsage()` hook (`useInfiniteQuery`), page component, nav link.
- Files: frontend/src/api/useAiUsage.ts, src/features/settings/UsagePage.tsx, SettingsLayout.tsx, routes.tsx.
- Verify: `cd frontend && npm run test -- src/features/settings`.

## Dependencies
US-061, US-013.

## Context pack
- this story; frontend/src/features/settings/TeamPage.tsx (pattern)
