# US-080 Review profile model and CRUD API
Epic: EPIC-09 Profiles and references / Product: both / Status: READY
Suggested model tier: small-ok — standard model and viewset.
Size: M

## Story
As a team admin, I want to store review instructions as named profiles, so that everyone reviews with the same team standards.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/ai-review-profiles/` → `{review_profiles[], max_length:5000, max_profiles:100, feature_available:true}` | EV query `aiReviewProfiles` | OBSERVED | High |
| Profile fields `id, name, instructions, library_key, file_kind, is_starter, position, reference_document_ids, created_at, updated_at, created_by{id,email,first_name,last_name}, updated_by` | same | OBSERVED | High |
| `file_kind` values `drawing` and `cad` | EV (`drawing`); settings tabs "Drawings / 3D CAD"; E §G5 (`cad`) | OBSERVED / INFERRED | Medium |
| Create/update/delete endpoints | E §4.2 | INFERRED (standard REST) | Medium |
| Who may edit profiles | — | ASSUMED: admins and members ("work on files") | — |

Observed list excerpt:
```json
{"review_profiles":[{"id":"<uuid>","name":"a","instructions":"Focus:\nWelds.","library_key":null,"file_kind":"drawing",
   "is_starter":false,"position":0,"reference_document_ids":[],"created_at":"...","updated_at":"...",
   "created_by":{"id":6173,"email":"...","first_name":"V","last_name":"M"},"updated_by":{"id":6173,"email":"...","first_name":"V","last_name":"M"}}],
 "max_length":5000,"max_profiles":100,"feature_available":true}
```

## Detailed requirements
### Data (app `profiles`)
`ReviewProfile` per data-model.md. `position` int, ordering by `(file_kind, position, created_at)`. `reference_documents` M2M to `ReferenceDocument` (model created in US-084; until then keep the M2M out and return `reference_document_ids: []`) — add the M2M in US-084.
### API
- `GET /api/ai-review-profiles/?file_kind=drawing|cad` (no param = all) → observed wrapper shape.
- `POST /api/ai-review-profiles/ {name (1–100), instructions (1–5000), file_kind}` → 201 profile; `position` = last + 1. 101st profile in the team → 400 `{"detail":"Your team has reached the limit of 100 profiles."}`.
- `PATCH /api/ai-review-profiles/<id>/ {name?, instructions?}` → 200; sets `updated_by`. `file_kind` can't change (400).
- `DELETE /api/ai-review-profiles/<id>/` → 204. Runs keep their snapshots (`review_profile_name`, `custom_instructions`), FK set null.
- `POST /api/ai-review-profiles/reorder/ {"file_kind","ids":[...]}` → 200; ids must be exactly the team's profiles of that kind, else 400.
- Permissions: admin and member; billing_admin 403; other team 404.

## Acceptance criteria
1. Creating a drawing profile returns 201 with the observed field names.
2. Instructions of 5001 characters → 400.
3. The 101st profile → 400 with the limit message.
4. Reordering changes `position` values to match the given order.
5. Deleting a profile used by a run leaves the run's snapshot intact.

## Out of scope
UI (US-081); wizard (US-083); starter library (US-082).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-080-01 | integration | create | 201, keys as observed |
| TC-080-02 | integration | 5001 chars / empty name | 400 / 400 |
| TC-080-03 | integration | 101st profile | 400 |
| TC-080-04 | integration | list `file_kind=cad` | only cad |
| TC-080-05 | integration | reorder valid / missing id | 200 / 400 |
| TC-080-06 | integration | delete used profile | run snapshot kept |
| TC-080-07 | integration | billing_admin / other team | 403 / 404 |
| TC-080-08 | integration | PATCH file_kind | 400 |

## Agent hints
1. Tests in `profiles/tests/test_api.py`.
2. App `profiles`: model, serializer (nested user summary), viewset with a custom `list` returning the wrapper, `reorder` action.
- Files: backend/profiles/models.py, serializers.py, views.py, urls.py, tests/test_api.py.
- Also: make US-060's `start_review` validate the profile via this model (team + `file_kind` matching the version's kind: drawing → `drawing`, model → `cad`).
- Verify: `cd backend && uv run pytest profiles ai -q`; migration check.

## Dependencies
US-021.

## Context pack
- this story; plan/01-architecture/data-model.md (ReviewProfile); backend/teams/permissions.py
