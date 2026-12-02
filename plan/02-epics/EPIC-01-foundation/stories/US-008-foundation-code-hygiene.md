# US-008 Foundation code hygiene and D-29/D-35 settings alignment
Epic: EPIC-01 Foundation / Product: both / Status: DONE (2026-12-02: renamed assistant_reply, wired LLM_FRONTIER_EMBED_MODEL, removed os.environ fallback and frontend hooks shim)
Suggested model tier: small-ok — mechanical renames, settings alignment, and test updates.
Size: S

## Story
As a maintainer, I want residual placeholder naming removed from the backend AI configuration, `FrontierProvider.embed()` wired to the `D-29` embedding setting, direct `os.environ` fallbacks removed from `get_provider()`, and the unused frontend `hooks/` shim deleted, so that the foundation codebase matches the cleaned plan and architecture rules.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Original assistant handle `@ai` and internal feature key `assistant_reply` | D-35; data-model.md §2 (`AIRun.kind`) | plan decision | High |
| Configurable embedding model defaulting to `text-embedding-3-large` | D-29 (`OQ-07`) | plan decision | High |
| Environment variables read only in `config/settings.py` | US-003; `CLAUDE.md` §5 | plan rule | High |

## Detailed requirements
- Rename `AI_FEATURE_PEN_ANSWER_PROVIDER` → `AI_FEATURE_ASSISTANT_REPLY_PROVIDER` in `backend/config/settings.py` and wherever feature routing reads it; rename `backend/ai/fixtures/pen_answer.json` → `assistant_reply.json` with neutral fake output (`{"text": "Fake assistant reply.", "confidence": "High"}`); update `backend/ai/tests/*` and `model_label` / `assistant_reply` assertions to match `data-model.md`.
- Add `LLM_FRONTIER_EMBED_MODEL` in `backend/config/settings.py` (default `"text-embedding-3-large"`, per `D-29`) and read `settings.LLM_FRONTIER_EMBED_MODEL` inside `FrontierProvider.embed()` instead of `LLM_FRONTIER_MODEL`.
- Remove direct `os.environ.get(...)` fallback from `backend/ai/providers/__init__.py::get_provider()` so `backend/config/settings.py` is the sole environment variable reader (`CLAUDE.md` §5, `US-003`).
- Delete unused shim `frontend/src/hooks/useHealth.ts` (and the empty `frontend/src/hooks/` directory).

## Acceptance criteria
1. Zero occurrences of `pen_answer` or `PEN_ANSWER` remain under `backend/` or `frontend/`, and backend AI routing/fixture naming matches the plan (`assistant_reply`, `AI_FEATURE_ASSISTANT_REPLY_PROVIDER`; `model_label` is deferred to the stories that create the `AIRun` and `Comment` models, `US-060`/`US-072`).
2. `FrontierProvider.embed()` reads and sends `settings.LLM_FRONTIER_EMBED_MODEL` (default `"text-embedding-3-large"`).
3. `get_provider()` honors Django `settings` only (`override_settings` controls routing even when `os.environ` differs, with zero `os.environ` access in `ai/providers/__init__.py`).
4. `frontend/src/hooks/useHealth.ts` (and empty `frontend/src/hooks/`) is removed; `cd backend && uv run pytest -q`, `ruff check`, and `cd frontend && npm run test && npm run lint && npm run typecheck` pass.

## Out of scope
- Moving `verification_tests/` or adding research-quarantine rules in `CLAUDE.md` / `AGENTS.md` §9 (already completed prior to `US-008`).
- Rewriting offline math probes into `spikes/` (`US-042`, `US-052`, `US-142`, `US-143`).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-008-01 | unit | `get_provider("assistant_reply").complete_text(...)` (fake) | returns `"Fake assistant reply."` from `assistant_reply.json` |
| TC-008-02 | unit | `FrontierProvider.embed()` with default and overridden `LLM_FRONTIER_EMBED_MODEL` | request payload uses `"text-embedding-3-large"` / custom value |
| TC-008-03 | unit | `get_provider()` under `override_settings` with differing `os.environ` | Django settings win; zero `os.environ` reads |
| TC-008-04 | check | grep `pen_answer` / `PEN_ANSWER`, inspect `frontend/src/hooks/`, run full CI gate | 0 hits, hook removed, backend + frontend checks pass |

## Agent hints
- Files: `backend/config/settings.py`, `backend/ai/providers/__init__.py`, `backend/ai/providers/frontier.py`, `backend/ai/fixtures/assistant_reply.json`, `backend/ai/tests/*`, delete `frontend/src/hooks/useHealth.ts`.
- Avoid: editing `research/`, reading `evidence/`, or leaving duplicate env readers outside `config/settings.py`.
- Verify: `cd backend && uv run ruff check . && uv run pytest -q`; `cd frontend && npm run lint && npm run typecheck && npm run test`.

## Dependencies
- Stories: US-003, US-004, US-006.
- Decisions: D-29, D-35.

## Context pack
- this story file
- `plan/01-architecture/data-model.md` (`AIRun`)
- `plan/04-open-questions/decisions-log.md` (`D-29`, `D-35`)
- `backend/config/settings.py`, `backend/ai/providers/__init__.py`, `backend/ai/providers/frontier.py`
