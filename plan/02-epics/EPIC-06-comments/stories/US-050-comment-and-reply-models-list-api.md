# US-050 Comment and reply models, list comments API
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — standard Django models, serializer and filtered list view.
Size: M

## Story
As a team member, I want to fetch every comment and its replies for a drawing version, so that the viewer and sidebar can show them.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| List path `GET /api/comments/?version=` | EV `authenticated_query_cache_dump.json` (query key `comments,<version>`); P2 §2.8 | OBSERVED | High |
| Comment fields (below) | EV query cache comment objects | OBSERVED | High |
| `source` on comments `user`\|`ai`; on replies `human`\|`ai` | P1 §2.9 (`V1Comment.source`); EV reply `source: "human"` | OBSERVED | High |
| `status` enum `open`\|`resolved`\|`dismissed` | P1 §2.9; `open`/`resolved` seen live in EV | OBSERVED | High |
| `shape` `pin`\|`cloud`, width/height nullable | P1 §2.9; EV | OBSERVED | High |
| `anchor` JSON for 3D, null for 2D | EV field `anchor: null`; content from P1 §3.7 | INFERRED | Medium |
| Reaction output shape | EV reply object | OBSERVED | High |
| Reaction storage table | data-model.md | ASSUMED | — |

Observed comment object (EV, trimmed):
```json
{
  "id": "054ebc0b-...", "drawing_version": "6af21c56-...", "page": 1,
  "x_percent": 50.2, "y_percent": 26.4, "shape": "pin",
  "width_percent": null, "height_percent": null,
  "text": "Weld metal is shown on both sides ...", "checklist_item": "",
  "status": "resolved", "source": "ai", "ai_confidence": "High",
  "ai_suggested_fix": "Add a weld specification ...", "ai_dismissed": false,
  "reference_citation": null, "pen_version": "2.2", "ai_review_profile_name": "a",
  "ai_review_run": "ad0eb86b-...", "anchor": null, "carried_from": null,
  "is_unpinned": false, "carried_from_version": null, "resolved_in_version_number": null,
  "created_by": null, "created_at": "2026-11-06T10:52:37.682887Z", "updated_at": "...",
  "user_feedback": "up",
  "replies": [
    { "id": "b3b82732-...", "text": "@pen should this be a fillet weld?", "source": "human",
      "created_by": { "id": 6173, "first_name": "Vignesh", "last_name": "M" },
      "created_at": "...", "reference_citation": null,
      "reactions": {"👀": 1}, "user_reactions": [], "reaction_users": {"👀": ["AI"]} },
    { "id": "d4901a2a-...", "text": "Yes, a fillet weld ...", "source": "ai",
      "created_by": null, "reactions": {}, "user_reactions": [], "reaction_users": {} }
  ]
}
```

## Detailed requirements
### Data (`backend/comments/models.py`)
- `Comment`: every field in data-model.md "Comment" [OBSERVED EV]. `ai_review_run` is a nullable FK; the target model doesn't exist until US-060, so store it as a nullable `UUIDField` named `ai_review_run_id` in this story and convert it to an FK in US-060 [ASSUMED, avoids a dependency on US-060]. `from_analyzers` is a JSON list, default `[]`.
- `x_percent`, `y_percent`, `width_percent`, `height_percent`: `DecimalField(max_digits=6, decimal_places=3)` with validators 0–100 [OBSERVED P1 §2.9 min/max; 3 decimals INFERRED from P1 §3.3 `toFixed(3)`].
- `Reply`: `id, comment (FK, related_name="replies"), text, source (human|ai), created_by (nullable), created_at, updated_at, reference_citation (JSON, null)` [OBSERVED EV].
- `Reaction`: `id, comment (nullable FK), reply (nullable FK), emoji (str ≤16), user (nullable FK), is_ai (bool), created_at`; DB check constraint: exactly one of comment/reply is set; unique together (comment, reply, emoji, user) [ASSUMED].
- Ordering: comments by `created_at`, replies by `created_at` [ASSUMED].
### API
`GET /api/comments/?version=<uuid>` → `200` list (not paginated) [OBSERVED EV: a plain array].
- Each item: all Comment fields above + `replies[]`; `created_by` is a nested `{id, first_name, last_name, email}` or `null`; comment-level `reactions`, `user_reactions`, `reaction_users` follow the same shape as replies [ASSUMED for comments, OBSERVED for replies].
- `reaction_users` lists display names (`"First Last"`); AI reactions appear as `"AI"` [OBSERVED].
- `user_reactions`: the emoji the requesting user has reacted with [INFERRED from field name].
- Missing `version` param → `400 {"detail": "version is required"}` [ASSUMED].
- A version in another team → `404` [architecture §3.5].
- Avoid N+1: `prefetch_related("replies", "reactions", "replies__reactions")`.
### Permissions
Authenticated team members with `can_work_on_drawings` (admin, member). `billing_admin` → 403 [OBSERVED role text EV settings tabs: "BILLING ADMIN ✗ Cannot work on files"].
### UI
None (the overlay and sidebar consume this in US-042/US-053). Add the hook `useComments(versionId)` and the TypeScript types in `src/api/`.

## Acceptance criteria
1. Given a version with two comments, one having two replies, when a team member calls the list endpoint, then they receive both comments with nested replies ordered by creation time.
2. Given a reply with an AI 👀 reaction, when listed, then `reactions` is `{"👀": 1}` and `reaction_users` is `{"👀": ["AI"]}`.
3. Given a version of another team, when listed, then the response is 404.
4. Given a billing_admin, when listing, then the response is 403.
5. Given no `version` parameter, then the response is 400.
6. Given `x_percent=101` on model save via `full_clean`, then a validation error is raised.

## Out of scope
- Creating, editing, resolving comments (US-051–US-056). Reactions endpoints (US-057). Any UI.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-050-01 | integration | Factory: version + 2 comments, 2 replies on the first; GET | 200, 2 items, first has 2 replies in order |
| TC-050-02 | integration | Reply with Reaction(is_ai=True, emoji="👀") | `reactions == {"👀":1}`, `reaction_users == {"👀":["AI"]}` |
| TC-050-03 | integration | User reacted 👍 on a comment | comment `user_reactions == ["👍"]` |
| TC-050-04 | integration | version from team B, user in team A | 404 |
| TC-050-05 | integration | billing_admin user | 403 |
| TC-050-06 | integration | no `version` | 400 |
| TC-050-07 | unit | Comment(x_percent=101).full_clean() | ValidationError |
| TC-050-08 | unit | Reaction with both comment and reply set | IntegrityError |
| TC-050-09 | integration | 20 comments × 3 replies | query count ≤ 6 (`django_assert_max_num_queries`) |
| TC-050-10 | unit (frontend) | `useComments` with MSW fixture | returns typed list |

## Agent hints
1. Write TC-050-01…09 in `backend/comments/tests/test_list.py` with factory_boy factories in `backend/comments/tests/factories.py`; run, confirm failures.
2. Create the `comments` app (`uv run python manage.py startapp comments`), register it in settings.
3. Add the models, run `makemigrations comments`.
4. Serializers: `ReplySerializer`, `CommentSerializer` with a `SerializerMethodField` per reaction field (shared helper `reaction_summary(qs, user)`).
5. `CommentViewSet` (list only in this story) filtered by version and team; route in `comments/urls.py`; include under `/api/`.
6. Frontend: add `Comment`, `Reply` types to `src/api/types.ts`, hook `src/api/useComments.ts`, test TC-050-10.
- Files: `backend/comments/{models.py,serializers.py,views.py,urls.py}`, `backend/comments/tests/test_list.py` (+ factories, migration, `src/api/useComments.ts`, `types.ts`).
- Pattern to copy: the `files` app viewset from US-030 (team-scoped queryset).
- Avoid: paginating this list; exposing `created_by.email` of other teams (impossible anyway with team scoping); adding create endpoints.
- Verify: `cd backend && uv run pytest comments -q`; `cd frontend && npm run test -- src/api/useComments`; lint commands from CLAUDE.md; `uv run python manage.py makemigrations --check --dry-run`.
- Stop and log a question if the US-030 Version model lacks a team path (you need `version.drawing.drive.team`).

## Dependencies
- Stories: US-030 (Version model), US-021 (permissions module, through US-030).
- Data or decisions: none.

## Context pack
- this story file
- plan/01-architecture/data-model.md (Comment, Reply, Reaction)
- plan/01-architecture/api-catalogue.md (Comments)
- plan/01-architecture/architecture.md §3, §6
- backend/files/views.py, backend/teams/permissions.py
