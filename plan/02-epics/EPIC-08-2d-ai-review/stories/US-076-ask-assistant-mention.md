# US-076 Ask Assistant with @ai in a reply
Epic: EPIC-08 2D AI review / Product: both / Status: READY
Suggested model tier: frontier-recommended — mention parsing, job flow and the AI prompt together.
Size: M

Naming: No vendor assistant names or mention handles (OQ-13). Our app uses the neutral handle `ASSISTANT_HANDLE` (default `ai`, so users type `@ai`) and the display name `ASSISTANT_NAME` (default "Assistant").

## Story
As an engineer, I want to mention the assistant in a reply and get an answer in the thread, so that I can ask follow-up questions about a finding.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Reply with the mention → response `ai_mention_triggered: true`, `ai_questions_remaining: 20` | P3 §2.4 | OBSERVED | High |
| AI adds 👀 to the human reply (`reaction_users {"👀": ["AI"]}`) | EV comments query | OBSERVED | High |
| AI answer arrives as a reply with `source: "ai"`, `created_by: null`, ~6 s later | P3 §2.4; EV | OBSERVED | High |
| Assistant answers cost 0 credits but are recorded | P3 §3 | OBSERVED | High |
| 👀 removed once answered | — | ASSUMED (A-09) | — |
| Quota 20 per user per month | P3 §2.4 value; scope ASSUMED (A-10) | OBSERVED value / ASSUMED scope | Medium |
| How the client receives the answer | — | ASSUMED: poll comments every 2 s while pending | — |

## Detailed requirements
### Backend
- Mention detection in `comments/services.py::create_reply`: case-insensitive regex `(^|\s)@<handle>\b`. If present and the user has quota left: create the reply, `add_ai_reaction(reply, "👀")`, create `AIReviewRun(kind="assistant_reply", drawing_version, status pending, created_by)` storing `{"comment_id", "reply_id"}` in `results` input field (`results={"input":{...}}`), record usage with credits 0 (US-061), enqueue `execute_run` on queue `ai`. Response: `ai_mention_triggered: true`, `ai_questions_remaining` = remaining after this one.
- Quota exhausted: reply is still created, no run, `ai_mention_triggered: false`, `ai_questions_remaining: 0`, plus `ai_mention_error: "Question limit reached for this month."` [ASSUMED field].
- Quota: `ASSISTANT_MONTHLY_QUESTIONS` (default 20) per user per calendar month, counted from `assistant_reply` runs.
- Handler `assistant_reply(run)`: context = the comment (issue, suggested fix, confidence, page, x/y), the thread replies (oldest first, max 20), the page image cropped around the pin (crop box 30 % × 30 % of the page centred on x/y, clamped; via `rasterize_page`), profile instructions of the originating run if any. Prompt files `ai/prompts/assistant_reply_system.md` / `_user.md` (our own text: concise engineering answer, ≤150 words, say when the drawing doesn't show enough). `complete_text(...)` with the crop image.
- On completion (in `execute_run` for this kind): create `Reply(source="ai", created_by=None, text=answer)`, remove the 👀 AI reaction. On failure: create an AI reply "Sorry, I couldn't answer that right now." and remove 👀 [ASSUMED].
- Mentions in a new top-level comment are not supported in v1 (only replies) [ASSUMED].
### UI
- Reply box hint: "Type @ai to ask the assistant" (handle from `VITE_ASSISTANT_HANDLE`).
- While any reply in the open thread has an AI 👀 reaction and no later AI reply, poll `["comments", versionId]` every 2 s (max 2 min).
- AI replies show the assistant name and an "AI" badge. Show "N questions left this month" under the reply box after a mention.

## Acceptance criteria
1. Posting "@ai is this a fillet weld?" returns `ai_mention_triggered: true` and the reply shows 👀 by "AI".
2. With the fake provider and eager jobs, an AI reply appears under it and 👀 is gone.
3. At 0 questions left, the reply is posted but no run starts and the limit message shows.
4. "@aircraft" does not trigger (word boundary).
5. A usage event with 0 credits is recorded per question.

## Out of scope
Drawing-level chat outside threads; streaming answers; public "ask" API.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-076-01 | unit | mention regex: "@ai hi", "Hi @AI", "@aircraft", "email@ai.com" | T, T, F, F |
| TC-076-02 | integration | reply with mention (eager, fake) | triggered true; AI reply created; 👀 removed |
| TC-076-03 | integration | quota exhausted | reply created, no run, remaining 0 |
| TC-076-04 | integration | provider error | apology reply, 👀 removed |
| TC-076-05 | unit | crop box at x=95, y=5 | clamped within page |
| TC-076-06 | integration | usage event | credits 0 |
| TC-076-07 | component | thread with pending 👀 | polling active; stops after AI reply |

## Agent hints
1. Write regex and crop unit tests first, then the integration flow.
2. Implement in this order: mention detection + quota → run creation → handler → completion hook → UI polling.
- Files: backend/comments/services.py, backend/ai/handlers.py, backend/ai/tasks.py, backend/ai/prompts/assistant_reply_system.md (+ _user.md), frontend/src/features/comments/CommentCard.tsx.
- Avoid: vendor assistant names or mention handles in UI or prompts; answering synchronously in the request.
- Verify: `cd backend && uv run pytest comments ai -q`; `cd frontend && npm run test -- src/features/comments`.

## Dependencies
US-054, US-057, US-060.

## Context pack
- this story; backend/comments/services.py; backend/ai/handlers.py, tasks.py, rasterize.py
