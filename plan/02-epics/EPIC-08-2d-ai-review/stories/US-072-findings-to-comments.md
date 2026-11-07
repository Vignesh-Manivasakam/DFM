# US-072 Turn findings into comments and an AI review decision
Epic: EPIC-08 2D AI review / Product: A / Status: READY
Suggested model tier: small-ok — mapping validated data into existing models.
Size: M

## Story
As an engineer, I want each AI finding to appear as a pinned comment and the AI's overall verdict as a review entry, so that I can discuss and resolve findings like any other comment.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Findings materialised as comments; `comment_id` in each finding | P3 §2.3; P1 §2.9 (V1Finding `comment_id`) | OBSERVED | High |
| AI comment fields `source:"ai", ai_confidence, ai_suggested_fix, ai_dismissed:false, pen_version, ai_review_profile_name, ai_review_run, shape:"pin"` | EV comments query | OBSERVED | High |
| AI review decision `{decision:"comment", comment:"<summary>\n\nThe AI suggests requesting changes.", is_ai:true, ai_recommendation:"request_changes", pen_version, ai_review_profile_name, ai_review_run}` | EV reviews query | OBSERVED | High |
| `GET /api/reviews/?version=` | EV query key `reviews` | OBSERVED | High |

Observed AI review object:
```json
{"id":"<uuid>","drawing_version":"<uuid>","decision":"comment",
 "comment":"The drawing is not ready for release: ... \n\nThe AI suggests requesting changes.",
 "is_ai":true,"ai_recommendation":"request_changes","pen_version":"2.2","ai_review_profile_name":"a",
 "ai_review_run":"<uuid>","created_by":null,"replies":[],"reply_count":0,"addressed_in_version_number":null,
 "reactions":{},"user_reactions":[],"reaction_users":{}}
```

## Detailed requirements
### Service `ai/materialise.py::materialise_drawing_review(run)` — called by `execute_run` after the handler succeeds, inside one transaction
1. For each finding: create `Comment(drawing_version, page, x_percent, y_percent, shape="pin", text=issue, status="open", source="ai", ai_confidence, ai_suggested_fix, ai_dismissed=False, from_analyzers, pen_version=settings.AI_MODEL_LABEL, ai_review_profile_name=run.review_profile_name, ai_review_run=run, created_by=None)`; write the new `comment_id` back into `run.results.findings[i]`.
2. Create `ReviewDecision(decision="comment", comment=summary + suffix, is_ai=True, ai_recommendation=recommendation, ai_review_run=run, created_by=None)`. Suffix: `"\n\nThe AI suggests requesting changes."` for request_changes; `"\n\nThe AI suggests approving."` for approve [second text ASSUMED].
3. AI decisions never change `Version.review_status` (that's for human decisions, US-090).
4. If materialisation fails, the run is marked failed and nothing is half-created (transaction).
### Data
`ReviewDecision` model in app `reviews` (fields per data-model.md) if US-090 hasn't created it; replies and reactions on decisions are out of v1 (return `[]`/`{}` and `reply_count: 0`).
### API
`GET /api/reviews/?version=<id>` → list of decisions in the observed shape, newest first. Team-scoped; billing_admin 403.

## Acceptance criteria
1. Given a run with 2 findings, completing it creates 2 AI comments with the observed fields and fills `comment_id` in results.
2. One AI review decision exists with the summary and suffix.
3. `GET /api/comments/?version=` returns the AI comments; `GET /api/reviews/?version=` returns the decision.
4. A failure during materialisation leaves no comments and the run failed.
5. Version `review_status` is unchanged.

## Out of scope
UI (US-073); feedback/dismiss (US-074); human decisions (US-090).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-072-01 | integration | complete fake run with 2 findings | 2 comments `source=ai`, comment_ids in results |
| TC-072-02 | integration | decision created | `is_ai`, suffix text by recommendation |
| TC-072-03 | integration | force exception on 2nd comment | 0 comments, run failed |
| TC-072-04 | integration | GET reviews other team | 404 for version |
| TC-072-05 | unit | approve suffix | "The AI suggests approving." |
| TC-072-06 | integration | review_status before/after | unchanged |

## Agent hints
1. Tests in `ai/tests/test_materialise.py` and `reviews/tests/test_list.py`.
2. Implement the service; call it from `ai/tasks.py` for `kind == "drawing_review"`; add the reviews list endpoint.
- Files: backend/ai/materialise.py, backend/ai/tasks.py, backend/reviews/models.py, serializers.py, views.py (+ urls).
- Avoid: creating comments outside the transaction; duplicating comment serializer logic.
- Verify: `cd backend && uv run pytest ai reviews comments -q`.

## Dependencies
US-071, US-050.

## Context pack
- this story; backend/ai/tasks.py; backend/comments/models.py; plan/01-architecture/data-model.md (Comment, ReviewDecision)
