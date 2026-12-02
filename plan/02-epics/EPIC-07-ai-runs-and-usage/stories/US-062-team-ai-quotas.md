# US-062 Team AI quotas
Epic: EPIC-07 AI runs and usage / Product: both / Status: READY (D-27)
Suggested model tier: small-ok — a check before run creation.
Size: S

## Story
As an operations owner, I want to cap AI spending per team, so that frontier API costs stay predictable.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Credit pool shared by the team, resets monthly | EV Subscription tab text ("Shared pool for all team members", "Resets on …") | OBSERVED | High |
| `overage_behavior: "autocharge"`, `can_use_overage`, `overage_cap` | EV subscription query | OBSERVED (billing) | High |
| Behaviour at 0 credits (block? message?) | — | Unknown (vendor run at 0 credits was charged, P3 §2.6) | — |

## Decision needed (OQ-05): what changes per option
| Option | Behaviour | Work |
|---|---|---|
| (a) No limits (recommended default) | usage recorded only | close the story |
| (b) Hard quota | `Quota(team, monthly_limit_units)`; `start_review` returns 402 `{"detail":"Your team has used its AI credits for this month."}` when `used_units + cost > monthly_limit_units`; usage summary fills `monthly_limit_units`, `remaining_units`; admin edits via `GET/PUT /api/team/quota/` and operator admin | usage/models.py, services.py, views.py, ai/services.py, Usage page field |
| (c) Soft quota | as (b) but the run starts and the shell banner (US-012 slot) warns admins | same files, no 402 |

## Acceptance criteria (option b)
1. Given quota 20 and 20 used, starting a review returns 402.
2. Given quota null, no limit applies.
3. Assistant answers (0 credits) are never blocked.

## Out of scope
Payments; per-user quotas.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-062-01 | integration | used 20 of 20, start review | 402 |
| TC-062-02 | integration | quota null | 201 |
| TC-062-03 | integration | assistant answer at full quota | allowed |

## Agent hints
- Implement the stub/unconstrained quota check function per `D-27` while recording usage in the ledger.
- Verify: `cd backend && uv run pytest usage ai -q`.

## Dependencies
US-061; decision D-27.

## Context pack
- this story; backend/usage/services.py; backend/ai/services.py
