# Definition of done

A story is done only when **every** item below is true. Report each item in your final message.

## Code and tests
1. The story's tests (`TC-###-nn`) were written first and now pass.
2. The full suites pass:
   - `cd backend && uv run pytest -q`
   - `cd frontend && npm run test`
   - For stories that list e2e tests: `cd frontend && npx playwright test e2e/<spec>.spec.ts`
3. Lint and types are clean: `cd backend && uv run ruff check . && uv run ruff format --check .` and `cd frontend && npm run lint && npm run typecheck`.
4. New migrations exist for model changes, and `uv run python manage.py makemigrations --check --dry-run` reports no changes.
5. Tests make no network calls. AI uses `LLM_PROVIDER=fake`. No API keys or passwords appear in code, fixtures or logs.

## Scope
6. Only files the story lists were changed (or the reason for any extra file is stated in the final message).
7. No endpoint, field or behaviour was added that the story doesn't specify.
8. Each requirement implemented matches its basis tag; nothing marked ASSUMED was presented as observed.

## Behaviour
9. Every acceptance criterion was checked one by one, with the result stated (pass, plus how it was verified).
10. UI stories handle the empty, loading and error states described.
11. Permission rules hold: wrong role gets 403; another team's object gets 404.

## Bookkeeping
12. The story's `Status` line is set to `DONE` (date + short note).
13. `plan/03-testing/traceability-matrix.md`: the story's row has its test IDs marked as passing.
14. Every assumption made during the work, and every unanswered question, is logged in `plan/04-open-questions/open-questions.md`.
15. No other story files were edited.
