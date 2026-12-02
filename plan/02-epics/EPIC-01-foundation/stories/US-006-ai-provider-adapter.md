# US-006 AI provider adapter (fake, frontier, local)
Epic: EPIC-01 Foundation / Product: both / Status: DONE
Suggested model tier: frontier-recommended — interface design that every AI story depends on; HTTP client details for two API styles.
Size: M

## Story
As a developer, I want one provider-neutral interface for all AI calls, with a deterministic fake for tests, so that AI features can be built and tested offline and the model choice stays a configuration setting.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| One adapter; fake/frontier/local | tech-stack.md DR-12, DR-13 | ASSUMED (decision) | High |
| Env var names | hardware-and-models.md §2 | ASSUMED (decision) | High |
| Record model, tokens, duration per call | hardware-and-models.md §3.4 | ASSUMED | High |
| Vendor used a frontier model (`ai_model: "gpt"`) | P3 §2.3 | OBSERVED (context only) | High |

## Detailed requirements
### Interface (`backend/ai/providers/base.py`)
```python
@dataclass
class AIResult:
    text: str                 # raw text output
    data: dict | list | None  # parsed JSON for complete_json, else None
    model: str
    tokens_in: int
    tokens_out: int
    duration_ms: int

class AIProviderError(Exception): ...   # message is safe to show to users

class AIProvider(Protocol):
    def complete_json(self, *, system: str, prompt: str, schema: dict,
                      images: list[bytes] | None = None, feature: str) -> AIResult: ...
    def complete_text(self, *, system: str, prompt: str,
                      images: list[bytes] | None = None, feature: str) -> AIResult: ...
    def embed(self, *, texts: list[str], feature: str) -> list[list[float]]: ...
```
- `complete_json` validates the parsed output against `schema` with `jsonschema`; on parse/validation failure it retries once with the error appended, then raises `AIProviderError("The AI response could not be read.")`.
### Selection (`backend/ai/providers/__init__.py`)
`get_provider(feature: str) -> AIProvider`: reads `AI_FEATURE_<FEATURE_UPPER>_PROVIDER`, else `LLM_PROVIDER`; values `fake | frontier | local`; unknown value → `ImproperlyConfigured`. Feature names used by later stories: `drawing_review`, `model_review`, `assistant_reply`, `profile_draft`, `reference_embed`.
### Fake (`fake.py`)
- Loads `backend/ai/fixtures/<feature>.json`; for `complete_json` returns `data` = file content; for `complete_text` returns the file's `"text"` key; `embed` returns deterministic vectors (length 8, from a hash of the text).
- Missing fixture → `AIProviderError("No fake fixture for feature <name>")`.
- tokens_in = len(prompt)//4, tokens_out = len(text)//4, duration_ms = 0, model = `"fake"`.
- Ship fixtures: `drawing_review.json`, `assistant_reply.json`, `profile_draft.json`, `model_review.json` (shapes are defined in their stories; for now each is a minimal valid example, e.g. `drawing_review.json` = `{"summary":"Fake summary.","recommendation":"request_changes","findings":[{"page":1,"issue":"Fake issue","x_percent":50.0,"y_percent":40.0,"confidence":"High","suggested_fix":"Fake fix","analyzer":"general"}]}`).
### Frontier (`frontier.py`)
- Env: `LLM_FRONTIER_BASE_URL`, `LLM_FRONTIER_API_KEY`, `LLM_FRONTIER_MODEL`, `LLM_FRONTIER_VISION_MODEL`, `LLM_FRONTIER_API_STYLE` (`openai` | `anthropic`, default `openai`; ASSUMED, OQ-04).
- Uses `httpx` directly (no vendor SDK required); timeout 180 s; images sent base64 PNG in the style's message format; the vision model is used when `images` is non-empty.
- Missing key → `AIProviderError("AI provider is not configured.")` (never log the key).
- Reads token usage from the response's usage block.
### Local (`local.py`)
- Ollama OpenAI-compatible endpoint `LLM_LOCAL_BASE_URL` (default `http://localhost:11434/v1`), models `LLM_LOCAL_MODEL`, `LLM_LOCAL_EMBED_MODEL`. Same request code path as frontier `openai` style (reuse a shared helper).
### Logging
`AI_LOG_PROMPTS` (default false): when true, log prompt/response at DEBUG. Never log API keys or image bytes.

## Acceptance criteria
1. Given `LLM_PROVIDER=fake`, when `get_provider("drawing_review").complete_json(...)` is called, then it returns the fixture as `data` and `model == "fake"` with no network access.
2. Given `AI_FEATURE_PROFILE_DRAFT_PROVIDER=local` and `LLM_PROVIDER=fake`, then `get_provider("profile_draft")` is the local provider and other features are fake.
3. Given a frontier response whose JSON fails the schema twice, then `AIProviderError` is raised after exactly 2 HTTP calls.
4. Given no `LLM_FRONTIER_API_KEY`, when a frontier call is made, then `AIProviderError("AI provider is not configured.")` is raised and no HTTP request is sent.
5. Every `AIResult` has `tokens_in`, `tokens_out`, `duration_ms` filled.

## Out of scope
Prompts and schemas for real features (their stories), streaming, cost tables, retries on HTTP 5xx beyond the one schema retry (the job layer handles failure, US-075).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-006-01 | unit | fake `complete_json` for `drawing_review` | data equals fixture |
| TC-006-02 | unit | fake with unknown feature | `AIProviderError` |
| TC-006-03 | unit | env override per feature | correct class returned |
| TC-006-04 | unit | `LLM_PROVIDER=bogus` | `ImproperlyConfigured` |
| TC-006-05 | unit | frontier with `httpx` mocked (respx) returning invalid then valid JSON | 2 calls, valid data returned |
| TC-006-06 | unit | frontier invalid twice | `AIProviderError`, 2 calls |
| TC-006-07 | unit | frontier without key | error, 0 calls |
| TC-006-08 | unit | frontier request with 1 image | request uses vision model; image base64 present |
| TC-006-09 | unit | fake `embed(["a","a","b"])` | vectors 1 and 2 equal, 3 differs, length 8 |

## Agent hints
1. `uv add httpx jsonschema` and `uv add --dev respx`.
2. Write tests in `ai/tests/test_providers.py` (all HTTP mocked with respx); see them fail.
3. Implement `base.py`, `fake.py`, `__init__.py`, then `frontier.py` and `local.py` sharing an `_openai_style_request()` helper.
- Files: `backend/ai/providers/base.py`, `fake.py`, `frontier.py`, `local.py`, `__init__.py` (+ `backend/ai/fixtures/*.json`, tests). Create the `ai` Django app if not present.
- Avoid: importing vendor SDKs; reading env vars outside `settings.py` (add the `LLM_*` keys to settings); real network in tests; printing keys.
- Verify: `cd backend && uv run pytest ai/tests/test_providers.py -q && uv run ruff check .`
- Stop and log a question (OQ-04) if the organisation's approved endpoint uses an API style other than OpenAI-compatible or Anthropic.

## Dependencies
- Stories: US-001
- Data or decisions: OQ-04 (PROVISIONAL default)

## Context pack
- this story file
- plan/01-architecture/hardware-and-models.md §2–§3
- plan/01-architecture/tech-stack.md DR-12, DR-13
