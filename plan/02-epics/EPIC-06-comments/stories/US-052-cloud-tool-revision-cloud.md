# US-052 Cloud tool: drag to create a revision cloud
Epic: EPIC-06 Comments / Product: A / Status: READY
Suggested model tier: small-ok — the cloud path algorithm is given in full below; the rest copies US-051.
Size: M

## Story
As a reviewer, I want to drag a rectangle on the drawing and get a scalloped revision cloud with my comment, so that I can mark a whole region.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `shape: "cloud"`, `width_percent`, `height_percent` | P1 §2.9 `V1Comment`; EV fields | OBSERVED | High |
| Cloud toolbar button | EV screenshot `authenticated_drawing_viewer_detailed.png` (third icon) | OBSERVED | Medium |
| Scallop algorithm: clockwise corners, `segments = max(2, round(edge/step))`, `r = 0.72*edge/segments`, arc flags `0 0 1` | P1 §3.4; P2 §4.2 | OBSERVED (bundle reconstruction) | Medium |
| Step size: `max(6, 0.012*max(w,h))` px | P2 §4.2 (P1 §3.4 says 16) | OBSERVED, files disagree; we use P2 | Low |
| Normalise negative drags (min x/y, abs w/h) | P1 §3.4; P2 §4.2 | OBSERVED | Medium |
| Clamp the box to the page, both client and server | — | ASSUMED | — |
| Anchor point `x_percent/y_percent` = top-left of the box | P1 §4.1 Stage 6 "pin positioned at (x̄min, ȳmin)" is design text | ASSUMED | Low |

Our own implementation is written from this spec; don't copy vendor code (plan Section 7).

## Detailed requirements
### Algorithm (`frontend/src/features/viewer2d/cloudPath.ts`)
```
normaliseBox(x1,y1,x2,y2) -> {x:min(x1,x2), y:min(y1,y2), w:|x2-x1|, h:|y2-y1|}
cloudStep(w,h) = max(6, 0.012*max(w,h))           // in pixels of the rendered page
cloudPath(x,y,w,h,step):
  corners = [(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)]   // clockwise in SVG coords
  d = "M x y"
  for each edge i in 0..3: len = hypot(dx,dy); n = max(2, round(len/step)); r = 0.72*len/n
     for s in 1..n: point = start + (end-start)*s/n; d += " A r r 0 0 1 px py"
  return d + " Z"   (numbers: r to 2 decimals, points to 1 decimal)
```
The path is computed from percent values converted to the current rendered pixel size, so it re-renders on zoom.
### API
`POST /api/comments/` with `shape:"cloud"`:
```json
{"version":"<uuid>","page":1,"x_percent":20,"y_percent":30,"width_percent":15,"height_percent":10,"shape":"cloud","text":"Redo this view"}
```
Server rules: if `shape="cloud"`, `width_percent` and `height_percent` are required and > 0; if negative, normalise (shift x/y, take abs); then clamp so that `x+w ≤ 100` and `y+h ≤ 100` (reduce w/h) [ASSUMED]. If `shape="pin"`, width/height must be null (ignore if sent). Boxes with w or h < 0.5 after clamping → 400 "Cloud is too small" [ASSUMED].
### UI
- "Cloud" toolbar button: mouse down starts, move shows a live dashed rectangle, mouse up shows the cloud and opens the composer from US-051 at the box's top-left.
- A drag smaller than 5 px in either direction is treated as cancelled [ASSUMED].
- The overlay (US-042) renders `shape="cloud"` comments with `cloudPath` and the comment number badge at the top-left.

## Acceptance criteria
1. Given cloud mode, when I drag from (100,100) to (300,200) px on a 1000×800 page and post text, then a comment with `x=10, y=12.5, w=20, h=12.5, shape="cloud"` is stored.
2. Given a drag from bottom-right to top-left, then the same box is stored as for the reverse drag.
3. Given any normalised box, then the generated path starts with `M`, ends with `Z`, has at least 8 arc commands, and all arcs use flags `0 0 1`.
4. Given POST with `x=95, w=20`, then the stored `width_percent` is 5.
5. Given POST with `shape="cloud"` and no width, then 400.
6. Given zoom changes, then the cloud stays around the same feature.

## Out of scope
- Polygon or freehand shapes; editing cloud geometry after creation; AI-created clouds.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-052-01 | unit | `normaliseBox(300,200,100,100)` | `{x:100,y:100,w:200,h:100}` |
| TC-052-02 | unit | `cloudStep(1000,500)` / `cloudStep(100,100)` | 12 / 6 |
| TC-052-03 | unit | `cloudPath(0,0,100,50,12)` | starts `M0.0 0.0`, ends ` Z`, arcs count = 8+4+8+4 = 24 (100/12≈8, 50/12≈4) |
| TC-052-04 | unit | tiny box `cloudPath(0,0,5,5,12)` | 2 arcs per edge (min 2) |
| TC-052-05 | integration | POST cloud w/h negative | stored normalised |
| TC-052-06 | integration | POST `x=95,w=20` | `width_percent=5` |
| TC-052-07 | integration | POST cloud without height | 400 |
| TC-052-08 | integration | POST pin with width sent | width null |
| TC-052-09 | component | drag in cloud mode, post (MSW) | POST body percent values per AC1 |
| TC-052-10 | component | 3 px drag | no composer opens |

## Agent hints
1. Write `cloudPath.test.ts` first (TC-052-01…04), then backend tests in `backend/comments/tests/test_create.py`.
2. Implement `cloudPath.ts` (pure functions only).
3. Extend `CommentCreateSerializer.validate()` with cloud rules.
4. Add drag handling to the overlay; reuse `toPercent` from `coords.ts` and the composer from US-051.
5. Render clouds in the overlay SVG layer.
- Files: `frontend/src/features/viewer2d/{cloudPath.ts,cloudPath.test.ts}`, overlay component from US-042, `backend/comments/serializers.py`, `backend/comments/tests/test_create.py`.
- Avoid: storing the SVG path; computing the path in percent space (scallops would stretch); counter-clockwise corner order (scallops would point inwards).
- Verify: `cd frontend && npm run test -- src/features/viewer2d`; `cd backend && uv run pytest comments -q`; lint and typecheck.
- Stop if the overlay from US-042 doesn't have an SVG layer; log a question.

## Dependencies
- Stories: US-051.
- Data or decisions: none.

## Context pack
- this story file
- frontend/src/features/viewer2d/ (coords.ts, overlay, CommentComposer.tsx)
- backend/comments/serializers.py
