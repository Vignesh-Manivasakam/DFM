# US-004 Lint, format, typecheck and task commands
Epic: EPIC-01 Foundation / Product: both / Status: DONE
Suggested model tier: small-ok — tool configuration only.
Size: S

## Story
As a developer or coding agent, I want one set of lint, format, typecheck and test commands, so that every story is checked the same way.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| ruff, ESLint, Prettier, `tsc --noEmit` | tech-stack.md DR-15 | ASSUMED (decision) | High |
| Commands as listed in CLAUDE.md §5 | CLAUDE.md | ASSUMED (decision) | High |

## Detailed requirements
- Backend: add `ruff` as a dev dependency; `[tool.ruff]` in `pyproject.toml`: `line-length = 100`, `target-version = "py312"`, rules `E,F,I,UP,B,DJ`; exclude `*/migrations/*`.
- Frontend: ESLint flat config (`eslint.config.js`) with `typescript-eslint`, `eslint-plugin-react-hooks`, `eslint-config-prettier`; `.prettierrc` (`singleQuote: true`, `semi: true`, `printWidth: 100`).
- `package.json` scripts: `lint` (`eslint . && prettier --check .`), `format` (`prettier --write .`), `typecheck` (`tsc --noEmit -p tsconfig.app.json` or the Vite template's project file).
- Root `Makefile` (optional convenience, ASSUMED) with targets `test`, `lint`, `check` that call exactly the CLAUDE.md commands. If `make` isn't available on Windows, the CLAUDE.md commands remain the source of truth.
- CI workflow file `.github/workflows/ci.yml` or equivalent (ASSUMED: CI system unknown; write it so it is easy to port): services postgres + redis; steps: `uv sync`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q`, `npm ci`, `npm run lint`, `npm run typecheck`, `npm run test`. Env `LLM_PROVIDER=fake`.
- Fix any lint findings in code from US-001..003.

## Acceptance criteria
- [x] 1. `cd backend && uv run ruff check . && uv run ruff format --check .` exits 0.
- [x] 2. `cd frontend && npm run lint && npm run typecheck` exits 0.
- [x] 3. Introducing an unused import in a backend file makes `ruff check` fail (then revert).
- [x] 4. Introducing a type error in `App.tsx` makes `npm run typecheck` fail (then revert).
- [x] 5. The CI file runs every command from CLAUDE.md "Lint / types" and "Backend/Frontend tests".

## Out of scope
E2E in CI (added by US-005), pre-commit hooks, coverage gates.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-004-01 | manual | run backend lint commands on clean tree | exit 0 |
| TC-004-02 | manual | run frontend lint + typecheck on clean tree | exit 0 |
| TC-004-03 | manual | add `import os` unused to `core/views.py`, run ruff | F401 reported |
| TC-004-04 | manual | add `const x: number = "a"` to `App.tsx`, run typecheck | TS2322 reported |

## Agent hints
1. Add configs; run each command; fix only lint findings, no logic changes.
- Files: `backend/pyproject.toml`, `frontend/eslint.config.js`, `frontend/.prettierrc`, `frontend/package.json`, `.github/workflows/ci.yml` (+ optional `Makefile`).
- Avoid: reformatting migrations; changing behaviour while fixing lint.
- Verify: commands in acceptance criteria 1–2, then `uv run pytest -q` and `npm run test`.
- Stop and log a question if the organisation uses a CI system other than GitHub Actions and you can't tell which.

## Dependencies
- Stories: US-001, US-002
- Data or decisions: none

## Context pack
- this story file
- CLAUDE.md §5 Commands
