# US-071 2D review prompt, output schema and provider call
Epic: EPIC-08 2D AI review / Product: A / Status: READY
Suggested model tier: frontier-recommended — prompt design and robust output validation determine review quality.
Size: M

## Story
As an engineer, I want the AI to read my drawing pages and return structured findings with locations, so that issues can be pinned on the sheet.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Result `{summary, recommendation, findings[]}`; finding `{page, issue, x_percent, y_percent, confidence High|Medium|Low, suggested_fix, from_analyzers[]}` | P3 §2.3 | OBSERVED | High |
| `recommendation` values `request_changes`, `approve` | P3 §2.3, §2.6 | OBSERVED | High |
| Profile instructions steer the review | P3 §2.2 (`instructions: "Focus:\nWelds."`); P1 §2.6 | OBSERVED | High |
| Frontier vision model for this feature | hardware-and-models.md §2 | plan decision (PROVISIONAL, OQ-04) | — |
| Prompt text and analyzer names | — | ASSUMED (our own; vendor prompts must not be reused, OQ-10) | — |
| How the vendor computes coordinates | RP row 50 | Unknown — spike US-141 measures our approach | — |

Reference & internal schema (captured vendor JSON omitted):
- Reference report: `LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md` §2.3 (completed 2D AI review findings payload)
- Internal output schema (`AIRun.results`, per `data-model.md` `AIRun` and `DRAWING_REVIEW_SCHEMA` below): `{"summary": str, "recommendation": "approve" | "request_changes", "findings": [{"page": int, "issue": str, "x_percent": number, "y_percent": number, "confidence": "High" | "Medium" | "Low", "suggested_fix": str | null, "from_analyzers": [str], "comment_id": uuid | null}]}`.

## Detailed requirements
### Files
- `backend/ai/prompts/drawing_review_system.md` — our own system prompt: role (experienced checker of mechanical drawings), task (find issues that would block manufacture or inspection), output rules (JSON only per schema; locate each finding by the centre of the affected feature as percentages of the page image width/height from the top-left; one finding per issue; confidence meaning; empty findings allowed), and a short list of general check areas (missing or conflicting dimensions, tolerances, datums and GD&T syntax, surface finish, threads, welds, title block, notes) written in our own words.
- `backend/ai/prompts/drawing_review_user.md` — template with placeholders `{profile_name}`, `{instructions}`, `{custom_instructions}`, `{page_count}`; says the images that follow are pages 1..N in order.
- `backend/ai/schemas.py` — JSON schema `DRAWING_REVIEW_SCHEMA`: summary (string ≤2000), recommendation (enum approve|request_changes), findings (array ≤50) of objects with required page (int), issue (string ≤2000), x_percent, y_percent (number), confidence (enum), optional suggested_fix (string ≤2000), analyzer (string, default "general").
### Handler `ai/handlers.py::drawing_review(run)` (replaces the US-060 placeholder)
1. Images & PDF text spans: `rasterize_all(version, max_px=settings.AI_PAGE_MAX_PX)` (US-070); also extract normalized PDF text spans + bounding boxes (top-left `[0, 100]` percent coordinates per page) via `pypdfium2` alongside page PNGs (falling back cleanly to `[]` on rasterized/scanned pages) so the prompt/grounding pipeline and spike US-141 can measure coordinate-snapping accuracy. If `page_count > settings.AI_MAX_PAGES` (default 10, from the vendor's 10-page binder threshold, P1 §2.3) → raise `AIProviderError("Drawings with more than 10 pages are not supported yet.")`.
2. Build prompts from the templates (missing profile → instructions "Standard Review: no custom instructions.").
3. `get_provider("drawing_review").complete_json(system, prompt, schema, images=[png bytes])` (the adapter retries once on invalid JSON, US-006).
4. Post-process (`ai/postprocess.py::clean_findings`): drop findings with page outside 1..page_count; clamp x/y to [0, 100]; trim whitespace; drop empty `issue`; de-duplicate findings on the same page with identical issue text; map `analyzer` to `from_analyzers: [analyzer]`.
5. Return `{"summary","recommendation","findings"}`.
Update `backend/ai/fixtures/drawing_review.json` to the schema (two findings, page 1).

## Acceptance criteria
1. With the fake provider and a 3-page fixture, the handler returns results matching the observed shape with `from_analyzers` lists.
2. A finding with `page: 7` on a 3-page drawing is dropped; `x_percent: 104` becomes 100.
3. An 11-page drawing fails with the readable message.
4. The prompt sent contains the profile instructions and exactly `page_count` images.
5. No vendor prompt text appears in `ai/prompts/` (manual check against P1 §2.6).
6. Vector PDF text spans with `[0, 100]` percent bounding boxes are extracted alongside page PNGs (empty list on scanned pages).

## Out of scope
Creating comments (US-072); UI (US-073); references (US-085); tiling for huge sheets (spike US-141 decides).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-071-01 | unit | `clean_findings` with page 7 / x 104 / empty issue / duplicate | dropped / clamped / dropped / one kept |
| TC-071-02 | unit | prompt builder with profile "Prioritize weld symbols" | contains text; placeholders all filled |
| TC-071-03 | integration | handler, fake provider, 3-page version | results valid against schema; provider received 3 images |
| TC-071-04 | integration | 11-page version | run failed with message |
| TC-071-05 | unit | schema rejects `confidence: "Very high"` | validation error |
| TC-071-06 | manual | eval harness run (US-140) on 5 drawings with a real key | JSON valid 5/5; results recorded |
| TC-071-07 | unit | extract PDF text spans via `pypdfium2` on vector vs scanned PDF | returns normalized `[0, 100]` percent bboxes for vector PDF, `[]` for scanned |

## Agent hints
1. Write unit tests for `clean_findings` and the prompt builder first, then the handler test with a spy provider.
2. Write the prompts in plain English; keep them under ~600 words; no vendor text.
- Files: backend/ai/prompts/drawing_review_system.md, drawing_review_user.md, backend/ai/schemas.py, backend/ai/postprocess.py, backend/ai/handlers.py (+ fixture update).
- Avoid: asking the model for pixel coordinates; sending the PDF file itself; logging images.
- Verify: `cd backend && uv run pytest ai -q`.
- Stop if: the provider can't take 10 images in one call — log an OQ with the provider limit instead of inventing a tiling scheme (spike US-141 covers it).

## Dependencies
US-060, US-070.

## Context pack
- this story; backend/ai/handlers.py, providers/base.py, rasterize.py; plan/01-architecture/hardware-and-models.md §2
