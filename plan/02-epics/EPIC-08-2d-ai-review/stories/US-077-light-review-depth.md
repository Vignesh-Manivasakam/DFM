# US-077 Quick screening ("quick") review mode
Epic: EPIC-08 2D AI review / Product: A / Status: READY (supersedes D-38)
Suggested model tier: small-ok — review_mode selector plus dedicated concise prompt and metering tier.
Size: S

## Story
As an engineer, I want a faster, lower-cost "Quick scan" (`quick`) review mode alongside the full `thorough` review, so that I can quickly check completeness before spending higher API token budget.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `depth: "light" \| "deep"` request parameter | P2 §2.3 | OBSERVED (bundle); renamed internally to `review_mode: "quick" \| "thorough"` | Medium |
| Prompt focus, token unit weights, and UI selector | — | Internal design for v1 (starting values chosen by us) | — |

## Detailed requirements
- **Backend:** Accept `review_mode: "quick" | "thorough"` (default `"thorough"`) in `POST /api/versions/{id}/ai-runs/` (replacing the temporary `US-060` 400 rejection of `"quick"`). Add `drawing_review_quick_system.md` / `_user.md` focused solely on high-level completeness checks (missing overall dimensions, unspecified material, missing title block/tolerances, unreadable views) using single-pass low-token budget (`AI_USAGE_UNITS["drawing_review"]["quick"] = 2` vs `10` for `"thorough"` — both unit costs are starting values chosen by us, tunable) and routing feature `"drawing_review_quick"` (can point to a faster/local model via `AI_FEATURE_DRAWING_REVIEW_QUICK_PROVIDER`).
- **UI:** Add `"Thorough review"` vs `"Quick scan"` segmented selector inside the Run Review dialog (`US-073`).

## Acceptance criteria
1. Posting `{"review_mode": "quick"}` starts a `drawing_review` run with `review_mode="quick"`, `usage_units=2`, and uses the `drawing_review_quick` prompts and provider override.
2. Posting `{"review_mode": "invalid"}` returns 400.

## Out of scope for first version
Automatic per-sheet batch execution across sheet sets (`US-123`).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-077-01 | integration | POST `{"review_mode": "quick"}` | 201, `review_mode="quick"`, `usage_units=2` |
| TC-077-02 | integration | POST `{"review_mode": "ultra"}` | 400 |
| TC-077-03 | unit | `get_provider("drawing_review_quick")` override | honors `AI_FEATURE_DRAWING_REVIEW_QUICK_PROVIDER` |
| TC-077-04 | component | Run Review dialog selects `"Quick scan"` | sends `review_mode: "quick"` |

## Agent hints
- Files: `backend/ai/{services.py,handlers.py,prompts/drawing_review_quick_*.md}`, `backend/config/settings.py`, `frontend/src/features/review/RunReviewDialog.tsx`.
- Verify: `cd backend && uv run pytest ai -q`; `cd frontend && npm run test -- src/features/review`.

## Dependencies
- Stories: US-073, US-008.

## Context pack
- this story; `US-060`, `US-071`, `US-073`
