# US-113 3D pins with occlusion fade and sidebar sync
Epic: EPIC-12 3D viewer / Product: B / Status: READY
Suggested model tier: frontier-recommended — per-frame projection and occlusion tests must stay fast.
Size: M

## Story
As an engineer, I want numbered pins on the model that fade when hidden and link to the sidebar, so that I can find each 3D comment.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| 3D pins are HTML overlays projected from 3D points each frame | P1 §3.8 | OBSERVED (bundle reconstruction) | Medium |
| Occluded pins get `opacity: 0.25`; backface check then raycast check | P1 §3.8 | OBSERVED (bundle reconstruction) | Medium |
| Shared comments sidebar | US-053 | plan decision | — |

## Detailed requirements
- For each comment with `anchor`, render a pin with drei `<Html position={anchor.hit_point + anchor.hit_normal × offset}>` (offset = 0.5 % of the model bounding radius), numbered like the 2D sidebar (US-053 numbering), same colours as US-042.
- Occlusion, evaluated at most 10 times per second (throttled in `useFrame`), not every frame:
  1. Backface: if `dot(normalize(pin − cameraPos), anchor.hit_normal) > 0.05` → occluded.
  2. Raycast from the camera to the pin against part meshes (`raycaster.far = distance`); a hit closer than `distance − ε` (ε = 0.1 % of radius) → occluded.
  Occluded pins: `opacity 0.25`, still clickable.
- Selecting a pin (or the comment in the sidebar) highlights the anchor faces (`highlightFaces([anchor.target, ...(anchor.extra_faces ?? [])])`), smoothly tweens the camera over `0.45 s` to `anchor.view` (`eye`, `look_at`) if present (else frames `anchor.hit_point` via `focusPoint`), and dims all non-selected part meshes to `15%` opacity (`opacity: 0.15`, `transparent: true`) — both `0.45 s` tween duration and `15%` dimming opacity are starting values chosen by us, tunable after usability testing. Deselecting or resetting Home restores full `1.0` opacity on all parts.
- Sidebar cards for 3D comments show "Face <n>" instead of "Page <n>".
- Resolved/dismissed pins grey.

## Acceptance criteria
1. A comment on the plate's top face shows pin "1" above that face.
2. Rotating so the top face looks away from the camera fades the pin to 0.25.
3. A pin inside a hole seen from the side (behind material) is faded.
4. Clicking a sidebar card highlights the face, tweens the camera over `0.45 s` to the saved view, and dims non-selected parts to `15%` opacity.
5. With 100 pins, orbiting stays smooth (occlusion throttled).
6. Clearing selection restores all parts to full opacity.

## Out of scope
Clustering of many pins; 3D clouds.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-113-01 | unit | `isBackfacing(pin, normal, cam)` cases | true/false as expected |
| TC-113-02 | unit | `pinOffset(hit_point, hit_normal, radius)` | `hit_point + hit_normal × 0.005r` |
| TC-113-03 | unit | throttle helper (10 Hz) | max 10 calls per simulated second |
| TC-113-04 | component | comments with anchors (mocked Canvas) | pins rendered with numbers |
| TC-113-05 | component | click sidebar card | `highlightFaces` and camera move called |
| TC-113-06 | e2e | fixture plate with a seeded 3D comment | pin visible; after rotating 180° pin opacity 0.25 |
| TC-113-07 | unit / component | select pin/card on multi-part model, then clear selection | camera tween uses `0.45 s` duration; non-selected parts dim to `0.15` opacity then restore `1.0` |

## Agent hints
1. Pure helpers in `features/viewer3d/occlusion.ts` with unit tests first.
- Files: src/features/viewer3d/Pins3D.tsx, occlusion.ts, ModelViewer.tsx, src/features/comments/CommentCard.tsx (label "Face n").
- Avoid: raycasting every pin every frame; React state updates per frame (mutate DOM style via refs).
- Verify: `cd frontend && npm run test -- src/features/viewer3d src/features/comments`.

## Dependencies
US-112, US-053.

## Context pack
- this story; frontend/src/features/viewer3d/ModelViewer.tsx, pick.ts; frontend/src/features/comments/numbering.ts
