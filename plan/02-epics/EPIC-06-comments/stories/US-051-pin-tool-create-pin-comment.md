# US-051 Pin tool: create a pin comment
Epic: EPIC-06 Comments / Product: A / Status: READY
Suggested model tier: small-ok — one POST endpoint plus a click handler that converts to percent.
Size: M

## Story
As a reviewer, I want to click a point on the drawing and type a comment, so that my remark is pinned to that exact feature.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/comments/` with `version, page, x_percent, y_percent, text` | P2 §2.8; api-catalogue | OBSERVED (bundle) | Medium |
| Coordinates 0–100, top-left origin, 3 decimals, clamped | P1 §3.3 (`clientToNormalizedPercent`, `toFixed(3)`, clamp 0–100) | OBSERVED (bundle reconstruction) | Medium |
| Toolbar has select, comment and cloud tools | EV screenshot `authenticated_drawing_viewer_detailed.png` (three icons under the menu) | OBSERVED | Medium |
| New user comment: `source="user"`, `status="open"`, `shape="pin"` | P1 §2.9 enums | INFERRED | High |
| Comment text required, max 5000 chars | — | ASSUMED | — |

## Detailed requirements
### API
`POST /api/comments/` body:
```json
{"version": "<uuid>", "page": 1, "x_percent": 42.5, "y_percent": 68.125, "shape": "pin", "text": "Missing tolerance"}
```
- `201` → the full comment object (same serializer as US-050, `replies: []`).
- Server sets `source="user"`, `status="open"`, `created_by=request.user`; ignores any client-sent `source`, `status`, `ai_*` fields [ASSUMED, security].
- Validation (`400 {"detail": ...}` or DRF field errors): `text` non-empty after trim, ≤5000 chars [ASSUMED]; `page` between 1 and `version.page_count` [INFERRED from page_count, EV]; `x_percent`/`y_percent` numbers 0–100 [OBSERVED P1 §2.9].
- `shape` defaults to `pin`; `cloud` is handled in US-052 (reject `cloud` here with 400 until US-052 lands is NOT needed: write serializer so cloud fields are optional; US-052 adds the cloud rules).
- Version of another team → 404. billing_admin → 403.
- **Drag-to-reposition (backend):** `PATCH /api/comments/<id>/` also accepts optional `{x_percent, y_percent}` (same `[0, 100]` validation, 3 decimals) for `source="user"` pin comments (reject coordinate edits on `source="ai"` with 400; enforce member/admin & team scope).
### UI (`frontend/src/features/viewer2d/`)
- Toolbar button "Comment" (speech-bubble icon) toggles pin mode; `Esc` returns to select mode [ASSUMED].
- In pin mode, clicking the page computes `x = (clientX - rect.left) / rect.width * 100`, same for y, rounded to 3 decimals and clamped to [0,100], where `rect` is the page canvas `getBoundingClientRect()` [OBSERVED P1 §3.3].
- In select mode, dragging an existing `source === "user"` pin updates a live preview over the canvas rect and commits `{x_percent, y_percent}` via `PATCH /api/comments/<id>/` on pointer release (invalidating `comments` query; disabled for `billing_admin`).
- A draft marker appears at the point with a popover: textarea, "Post" and "Cancel". "Post" disabled while text is empty or while saving.
- On success: the popover closes, `comments` query is invalidated, the new pin shows with its number. On error: inline error text in the popover, text kept.
- Strings in `features/viewer2d/strings.ts`.

## Acceptance criteria
1. Given pin mode on page 1, when I click the centre of the page and post "Check radius", then a comment with `page=1`, `x_percent≈50`, `y_percent≈50`, `shape="pin"`, `source="user"`, `status="open"` is created and appears as a pin.
2. Given the viewer at 200 % zoom, when I click the same feature, then the stored percentages match those at 100 % within 0.5.
3. Given empty text, then "Post" is disabled.
4. Given `page=3` on a 1-page version, then the API returns 400.
5. Given a client sends `source="ai"`, then the stored comment still has `source="user"`.
6. Given a billing_admin, then POST returns 403; given another team's version, 404.
7. Dragging an existing user pin in select mode updates its percent coordinates via `PATCH /api/comments/<id>/` and keeps the updated position after reload.

## Out of scope
- Clouds (US-052), sidebar (US-053), editing (US-056), 3D anchors (US-112).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-051-01 | integration | valid POST | 201, fields as AC1 |
| TC-051-02 | integration | `text: "   "` | 400 |
| TC-051-03 | integration | 5001-char text | 400 |
| TC-051-04 | integration | `x_percent: -1` / `101` | 400 |
| TC-051-05 | integration | `page: 3`, page_count 1 | 400 |
| TC-051-06 | integration | body includes `source:"ai", status:"resolved"` | stored `user`/`open` |
| TC-051-07 | integration | billing_admin / other team | 403 / 404 |
| TC-051-08 | unit (frontend) | `toPercent({clientX:150, clientY:50}, rect{left:100,top:0,width:200,height:100})` | `{x:25, y:50}` |
| TC-051-09 | unit (frontend) | click outside rect | clamped to 0 or 100 |
| TC-051-10 | component | pin mode, click, type, Post (MSW 201) | POST body correct, popover closes |
| TC-051-11 | component | MSW 400 | error text shown, text kept |
| TC-051-12 | integration / component | drag existing user pin to new spot on canvas | `PATCH /api/comments/{id}/` sends clamped `{x_percent, y_percent}` and pin persists at new spot |

## Agent hints
1. Write backend tests in `backend/comments/tests/test_create.py`, frontend tests next to the components; confirm failures.
2. Add `create` to `CommentViewSet` with a `CommentCreateSerializer` (write fields only) returning `CommentSerializer` output.
3. Put the percent maths in `frontend/src/features/viewer2d/coords.ts` (pure function `toPercent`).
4. Add `PinTool` behaviour to the overlay from US-042 and a `CommentComposer` popover component.
5. Add `useCreateComment` mutation to `src/api/useComments.ts`.
- Files: `backend/comments/{serializers.py,views.py}`, `frontend/src/features/viewer2d/{coords.ts,CommentComposer.tsx}`, `frontend/src/api/useComments.ts` (+ tests).
- Pattern to copy: US-050 serializer; US-042 overlay component.
- Avoid: storing pixels; computing from the scrolled container instead of the canvas rect; trusting client `source`.
- Verify: `cd backend && uv run pytest comments -q`; `cd frontend && npm run test -- src/features/viewer2d`; lint and typecheck.
- Stop if US-042 has no hook point for click handling on the page; log a question rather than restructuring the overlay.

## Dependencies
- Stories: US-050, US-042.
- Data or decisions: none.

## Context pack
- this story file
- plan/01-architecture/api-catalogue.md (Comments)
- plan/01-architecture/data-model.md (Comment)
- frontend/src/features/viewer2d/ (overlay from US-042), backend/comments/
