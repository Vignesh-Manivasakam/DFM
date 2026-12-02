# US-083 Profile drafting wizard
Epic: EPIC-09 Profiles and references / Product: both / Status: READY
Suggested model tier: frontier-recommended — combines a multi-step UI with an AI call and validation.
Size: M

## Story
As a team admin, I want to answer a few questions and get a drafted profile, so that I don't start from a blank page.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/review-onboarding/` → `{eligible, outcome, options:{focus:[{key,label,in_list}]}, prefill_focus_text}`; focus keys `missing_dimensions`, `tolerances_gdt`, `welds`, `bom_balloons` | EV `authenticated_review_onboarding.json` | OBSERVED | High |
| `POST /api/review-onboarding/draft/ {focus[], focus_text, rules, dont_flag}` → `{name, instructions, source:"llm", drafted_by_ai_model, asked_about, max_length:5000}` | P3 §2.2 | OBSERVED | High |
| `POST /api/review-onboarding/profile/ {name, instructions}` → profile | P3 §2.2 | OBSERVED | High |
| Draft output format "Focus:\n<items>." | P3 §2.2 (`"instructions":"Focus:\nWelds."`) | OBSERVED | High |
| Local model allowed for this feature | hardware-and-models.md §2 | plan decision | — |

Reference & internal schema (captured vendor JSON omitted):
- Reference report: `LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md` §2.2 (profile drafting wizard output)
- Internal output schema (`AIReviewRun.results` for `kind="profile_draft"`, per `data-model.md` `AIReviewRun` and `api-catalogue.md` `Profiles, references`): `{"name": str (<=60 chars), "instructions": str (starts with "## Review Scope", <=5000 chars), "asked_about": str, "source": "llm", "drafted_by_ai_model": str, "max_length": 5000}`.

## Detailed requirements
### API (app `profiles`)
- `GET /api/review-profiles/wizard/` → `{"options":{"focus":[...4 observed items...]}}` (we drop `eligible`, `outcome`, `prefill_focus_text` — onboarding-gating not needed) [ASSUMED simplification].
- `POST /api/review-profiles/wizard/draft/` body `{focus: [keys], focus_text (≤500), rules (≤2000), dont_flag (≤2000), file_kind}` → runs synchronously? No: AI calls run as jobs. Create `AIReviewRun(kind="profile_draft", file_version=None)` — make `file_version` nullable for this kind — enqueue, return 202 `{"run_id"}`; client polls `GET /api/ai-review/<id>/status/`; `results` = `{"name","instructions","asked_about","source":"llm","drafted_by_ai_model"}`.
- If neither focus nor any text is given → 400.
- Handler `profile_draft`: prompt files `ai/prompts/profile_draft_system.md` / `_user.md` (our text): write concise review instructions starting with "## Review Scope" then bullet-like lines; include "## Mandatory Rules" and "## Exclusions" sections only when given; ≤1500 characters; `complete_json` with schema `{name (≤60), instructions (≤5000)}`. `asked_about` = labels of chosen focus + focus_text joined by ", ".
- `POST /api/review-profiles/wizard/commit/ {name, instructions, file_kind}` → same validation as US-080 create → 201.
- Feature provider: `AI_FEATURE_PROFILE_DRAFT_PROVIDER` (default = `LLM_PROVIDER`). No usage credits (0) but a usage event is recorded [ASSUMED].
### UI
"Draft with AI" in US-081 opens a 3-step modal: (1) checkboxes for the four focus options + "Anything else?" text; (2) "Rules we always apply" and "Things not to flag" textareas; (3) spinner "Drafting…" then an editable preview (name + instructions with counter) and "Save profile". Back/Cancel at each step.

## Acceptance criteria
1. `GET /api/review-profiles/wizard/` returns the four observed focus options.
2. With the fake provider, drafting returns a run that completes with `instructions` starting "## Review Scope".
3. An empty request returns 400.
4. Saving the preview creates a profile of the current tab's `file_kind`.
5. The provider used follows `AI_FEATURE_PROFILE_DRAFT_PROVIDER`.

## Out of scope
Asking clarifying follow-up questions (vendor `asked_about` suggests it; behaviour unknown).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-083-01 | integration | GET options | 4 items with key/label/in_list |
| TC-083-02 | integration | draft (eager, fake fixture `profile_draft.json`) | 202, run completed, results keys |
| TC-083-03 | integration | empty body | 400 |
| TC-083-04 | integration | save profile 5001 chars | 400 |
| TC-083-05 | unit | `get_provider("profile_draft")` with env override local | LocalProvider |
| TC-083-06 | component | full wizard (MSW) | profile POST with edited text |

## Agent hints
1. Tests first; make `AIReviewRun.file_version` nullable in a migration (only `profile_draft` may be null — enforce in `start_*` services).
- Files: backend/profiles/onboarding.py (views), backend/ai/handlers.py, backend/ai/prompts/profile_draft_system.md (+ _user.md), frontend/src/features/settings/DraftWizard.tsx.
- Avoid: vendor focus wording beyond the four observed labels; synchronous AI call in the view.
- Verify: `cd backend && uv run pytest profiles ai -q`; `cd frontend && npm run test -- src/features/settings`.

## Dependencies
US-081, US-006.

## Context pack
- this story; backend/ai/services.py, handlers.py; frontend/src/features/settings/ReviewProfilesPage.tsx
