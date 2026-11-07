# US-061 Usage ledger and team usage API
Epic: EPIC-07 AI runs and usage / Product: both / Status: READY
Suggested model tier: small-ok — one model, one hook, one read endpoint.
Size: S

## Story
As a team admin, I want a record of every AI run and its cost, so that I can see who uses AI and how much.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/team/ai-usage/` → `{events[], credits_summary}` | P3 §3; EV ai-usage (via E §2.4, matches the Subscription tab text) | OBSERVED | High |
| Event fields `type ("usage"|"reset"), id, date, user_name, drawing_name, version_number, period_usage, credits_included, credits` | same | OBSERVED | High |
| Summary fields `credits_included, credits_used, credits_remaining, overage_used, current_period_start, current_period_end` | same | OBSERVED | High |
| Assistant follow-up recorded with `credits: 0` | P3 §3 | OBSERVED | High |
| `period_usage` = running total in the period | P3 §3 values 10, 10, 20 | INFERRED | Medium |

Observed excerpt:
```json
{"events":[{"type":"usage","id":"<uuid>","date":"2026-11-06T11:00:25+00:00","user_name":"V M","drawing_name":"mounting-bracket","version_number":1,"period_usage":20,"credits_included":0,"credits":10},
           {"type":"reset","date":"2026-11-06T04:41:44+00:00","credits_available":0}],
 "credits_summary":{"credits_included":0,"credits_used":0,"credits_remaining":0,"overage_used":0,
                    "current_period_start":"2026-11-06T04:41:44Z","current_period_end":"2026-12-06T04:41:44Z"}}
```

## Detailed requirements
### Data (app `usage`)
`UsageEvent(id, team, type usage|reset, date, user FK null, user_name, drawing_name, version_number, credits int, period_usage int, run FK null, credits_available int null)`.
Period: calendar month in UTC [ASSUMED; vendor uses the team creation date anniversary]. A `reset` event is written lazily when the first event of a new month is recorded.
### Hook
`usage.services.record_run(run)`: called by `ai.services.start_review` (US-060) — at creation, as observed (event date ≈ run creation time) — and by US-076 for assistant answers with `credits=0`. `period_usage` = sum of `credits` in the current period after this event.
If a run fails, write a second `usage` event with negative credits (`-credits_charged`) and `drawing_name` suffixed " (refund)" [ASSUMED; vendor behaviour on failure unknown].
### API `GET /api/team/ai-usage/?page=`
Observed shape; events newest first, 50 per page (`events` + `next` page number) [ASSUMED paging]. `credits_summary`: `credits_used` = period sum; `credits_included` and `credits_remaining` = null when no quota (US-062); `overage_used` = 0. Allowed: admin, member, billing_admin (read). Team-scoped.

## Acceptance criteria
1. Starting a deep review writes one usage event with `credits: 10` and the drawing's name and version.
2. A failed run writes a refund event with `-10`.
3. The first event in a new month is preceded by a reset event.
4. `credits_summary.credits_used` equals the sum of the current period.
5. Events of other teams never appear.

## Out of scope
Quotas (US-062); page (US-063).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-061-01 | integration | start review | 1 event credits 10 |
| TC-061-02 | integration | run fails | refund event −10, period sum 0 |
| TC-061-03 | unit | events across a month boundary (freezegun) | reset event inserted |
| TC-061-04 | integration | GET as billing_admin | 200 |
| TC-061-05 | integration | other team's events | absent |
| TC-061-06 | unit | `period_usage` after 10 + 10 | 20 |

## Agent hints
1. Tests in `usage/tests/test_ledger.py` (use freezegun for dates).
2. App `usage`: model, `services.record_run`, `services.refund_run`, view; wire the hook in `ai/services.py` and `ai/tasks.py` (on failure).
- Files: backend/usage/models.py, services.py, views.py, urls.py, backend/ai/services.py (one call).
- Verify: `cd backend && uv run pytest usage ai -q`; migration check.

## Dependencies
US-060, US-021.

## Context pack
- this story; backend/ai/services.py; backend/teams/permissions.py
