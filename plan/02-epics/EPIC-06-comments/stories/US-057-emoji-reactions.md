# US-057 Emoji reactions on comments and replies
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — a toggle endpoint and an aggregation.
Size: S

## Story
As a reviewer, I want to react with an emoji, so that I can acknowledge a comment without writing a reply.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/comments/{id}/react/ {emoji}` | P2 §2.8 | OBSERVED (bundle) | Medium |
| `POST /api/replies/{id}/react/` | E §1.3 | INFERRED (no raw evidence) | Low |
| Output per item: `reactions {emoji: count}`, `user_reactions [emoji]`, `reaction_users {emoji: [names | "AI"]}` | EV comments query | OBSERVED | High |
| Allowed emoji set (8 fixed) | OQ-11 | ASSUMED (A-17) | — |

Reference capture & internal schema (captured vendor JSON omitted):
- Raw capture: `evidence/authenticated_query_cache_dump.json` (`queryKey: ["comments", ...]`, nested `replies[]` reaction fields)
- Internal schema: `plan/01-architecture/data-model.md` (`Reaction`) and `plan/01-architecture/api-catalogue.md` (`Comments`)

## Detailed requirements
### Data
`Reaction(id, comment FK null, reply FK null, emoji, user FK null, is_ai bool, created_at)`. Exactly one of comment/reply set (check constraint). Unique `(comment, emoji, user)` and `(reply, emoji, user)` for humans; one AI reaction per emoji per item.
### API
- `POST /api/comments/<id>/react/` and `POST /api/replies/<id>/react/` body `{"emoji": "👍"}` → toggles the current user's reaction; returns 200 with the item's `reactions`, `user_reactions`, `reaction_users`.
- Allowed emoji: `ALLOWED_REACTIONS` setting, default `["👍","👎","❤️","🎉","😄","👀","✅","❓"]`; others → 400.
- Serializer for comments and replies always includes the three fields; `reaction_users` lists display names (`first_name last_name`), or `"AI"` for `is_ai` rows.
- Service `add_ai_reaction(item, emoji)` / `remove_ai_reaction(item, emoji)` for US-076 (no endpoint).
- Other team → 404; billing_admin → 403.
### UI
Under each comment and reply: reaction chips "👍 2" (highlighted if mine; tooltip lists names); a "+" button opens a small picker with the allowed set. Clicking a chip toggles my reaction.

## Acceptance criteria
1. Reacting 👍 adds it with count 1 and `user_reactions` contains 👍; reacting again removes it.
2. An unsupported emoji returns 400.
3. Two users reacting 👍 give count 2 and both names in `reaction_users`.
4. AI reactions appear as "AI" in `reaction_users`.

## Out of scope
Notifications about reactions.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-057-01 | integration | toggle on, toggle off | count 1, then key absent |
| TC-057-02 | integration | emoji "🍕" | 400 |
| TC-057-03 | integration | two users | count 2, two names |
| TC-057-04 | unit | `add_ai_reaction` then serialize | `{"👀":["AI"]}` |
| TC-057-05 | integration | reply react | 200 |
| TC-057-06 | integration | other team / billing_admin | 404 / 403 |
| TC-057-07 | component | click chip (MSW) | highlighted state toggles |

## Agent hints
1. Tests in `comments/tests/test_reactions.py`.
2. Model + migration, `services.toggle_reaction`, aggregation helper used by both serializers, two actions.
- Files: backend/comments/models.py, services.py, serializers.py, views.py; frontend/src/features/comments/Reactions.tsx.
- Avoid: N+1 queries — prefetch reactions with users.
- Verify: `cd backend && uv run pytest comments -q`; migration check.

## Dependencies
US-054.

## Context pack
- this story; backend/comments/serializers.py, models.py
