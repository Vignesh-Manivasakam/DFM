# US-112 Create a comment on a 3D face
Epic: EPIC-12 3D viewer / Product: B / Status: READY
Suggested model tier: small-ok — reuses the comment API with an `anchor` instead of page coordinates.
Size: M

## Story
As an engineer, I want to click a face and write a comment, so that my remark is attached to that exact surface.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Surface click payload `{point, normal, node, part, face, camera:{position, target}}` | P1 §3.7 | OBSERVED (bundle reconstruction) | Medium |
| Comment field `anchor` (null for 2D comments) | EV comments query | OBSERVED (field) | High |
| Anchor content for 3D | — | INFERRED (A-11); confirm with capture G7 step 3 | Low |

## Detailed requirements
### API (extends `POST /api/comments/`)
Body for models: `{"version": "<uuid>", "text": "...", "anchor": {"face": "face-6", "part": 0, "node": "plate", "point": [x,y,z], "normal": [nx,ny,nz], "camera": {"position": [...], "target": [...]}}}`.
Validation when the version's drawing is `kind=model`: `anchor` required; `page`, `x_percent`, `y_percent` must be absent/null (400 otherwise); `face` must exist in the version's `faces.json` (400 "Unknown face."); `point`, `normal`, camera vectors are 3 finite numbers; `normal` re-normalised server-side; `shape` stored as `"pin"`. For `kind=drawing`, `anchor` must be absent (400).
Response: the standard comment object with `anchor`.
### UI
- Toolbar (shared toolbar row) for models: Select and Comment tools (no cloud).
- In Comment mode, clicking a face (US-111 `onFacePick`) shows a composer popover at the click point (drei `Html`) with the same textarea/Post/Cancel behaviour as US-051 (reuse `CommentComposer`).
- After posting: comments refetch; the new pin appears (US-113).

## Acceptance criteria
1. Clicking a face in Comment mode and posting stores a comment with `anchor.face` equal to the picked face and `page` null.
2. A 3D comment with an unknown face id returns 400.
3. Sending `x_percent` for a model version returns 400; sending `anchor` for a drawing returns 400.
4. billing_admin 403; other team 404.

## Out of scope
Pin rendering (US-113); cloud shapes in 3D.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-112-01 | integration | valid 3D comment on fixture model | 201, anchor stored, normal unit length |
| TC-112-02 | integration | face "face-99" | 400 |
| TC-112-03 | integration | model + x_percent / drawing + anchor | 400 / 400 |
| TC-112-04 | integration | normal [0,0,2] | stored [0,0,1] |
| TC-112-05 | integration | billing_admin / other team | 403 / 404 |
| TC-112-06 | component | pick + post (MSW) | POST body with anchor |

## Agent hints
1. Backend tests in `comments/tests/test_create_3d.py` (use the converted fixture or a factory that writes a small faces.json).
- Files: backend/comments/serializers.py, backend/comments/services.py; frontend/src/features/viewer3d/ModelViewer.tsx, Composer3D.tsx, src/features/viewer2d/CommentComposer.tsx (reuse, minimal change).
- Avoid: storing screen coordinates; a new endpoint.
- Verify: `cd backend && uv run pytest comments -q`; `cd frontend && npm run test -- src/features/viewer3d`.

## Dependencies
US-111, US-050.

## Context pack
- this story; backend/comments/serializers.py; frontend/src/features/viewer2d/CommentComposer.tsx; frontend/src/features/viewer3d/pick.ts
