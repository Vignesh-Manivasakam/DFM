# EPIC-08 2D AI review

Product: **A (2D drawing review)**; US-074, US-075 and US-076 are shared with B.

## Goal
A user runs an AI review on a drawing version. The worker sends the page images to the AI provider, gets structured findings back, and turns each finding into a pinned AI comment plus an AI review decision (summary + recommendation). Users rate or dismiss findings, see failures and retry, ask the assistant follow-up questions with `@ai`, and move between findings on multi-page drawings.

## Scope
**In:** page rasterisation; our own review prompt and JSON schema; validation; findings → comments; AI review decision; run dialog with polling; feedback and dismiss; failure and retry; assistant mentions in replies with a per-user question quota; multi-page finding navigation.
**Out:** light depth (US-077, blocked); profile picker (US-086, EPIC-09); reference documents (US-085); 3D reviews (EPIC-11/12); title-block readout (US-043); result caching (`cache_hit` is always false in v1); custom instructions per run in the UI.

## Stories in build order
| Order | ID | Title | Status | Size |
|---|---|---|---|---|
| 1 | US-070 | Page rasterisation for AI input | READY | S |
| 2 | US-071 | 2D review prompt, output schema and provider call | READY | M |
| 3 | US-072 | Turn findings into comments and an AI review decision | READY | M |
| 4 | US-073 | Run-review dialog, progress polling, results refresh | READY | M |
| 5 | US-074 | Finding feedback (up/down) and dismiss | READY | S |
| 6 | US-075 | Failed runs and retry | READY | S |
| 7 | US-076 | Ask the assistant with @ai in a reply | READY | M |
| 8 | US-078 | Multi-page findings navigation | READY | S |
| — | US-077 | Light review depth | BLOCKED-BY-DATA | S |

## Runnable milestone (M4)
After US-073: with `LLM_PROVIDER=fake`, upload a PDF, click **Run AI review**, watch the status move from `pending` to `completed`, and see the AI pins plus the summary in the sidebar. With frontier keys set (eval environment), the same flow runs on a real model.

## Exit criteria
1. US-070 to US-076 and US-078 are DONE, with all tests passing on the fake provider.
2. The Playwright spec `frontend/e2e/ai-review.spec.ts` covers: run review, then findings visible, then thumbs up, dismiss, resolve, then `@ai` question answered.
3. A failed provider call ends in `failed`, with a readable message and a working retry.
4. One manual run on 5 drawings from the evaluation set (US-140) with the frontier provider gives valid JSON every time (or the retry recovers it).
5. No vendor assistant names or mention handles and no vendor prompt text appear in code or UI.
