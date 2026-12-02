# US-042 Percent-coordinate overlay for pins and clouds
Epic: EPIC-05 2D viewer / Product: A / Status: READY
Suggested model tier: small-ok — pure maths plus absolutely positioned elements.
Size: S

## Story
As a reviewer, I want comments drawn at their exact spot on the page at any zoom, so that every pin points at the right feature.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Locations: `page`, `x_percent`, `y_percent` (0–100, top-left); clouds add `width_percent`, `height_percent`; `shape: pin|cloud` | P1 §2.9 (V1Comment); EV comment objects; P3 §2.3 | OBSERVED | High |
| Pin placed with `left: x%`, `top: y%`, centred on the point | P2 §4.1 (`translate(-50%,-50%)`); P1 §3.3 (24 px offset) | OBSERVED; sources differ on detail | Medium |
| Numbered round pin badge on the drawing | EV viewer screenshot (circle "1") | OBSERVED | High |
| Scalloped cloud outline | US-052 owns the algorithm | — | — |

## Detailed requirements
### Component `features/viewer2d/Overlay.tsx`
Props: `comments` (for one page), `numbers` (map id → display number, supplied by the caller), `selectedId`, `onSelect(id)`. Rendered inside the page wrapper with `position:absolute; inset:0` over the canvas. It has two layers:
- **SVG layer** (`<svg>` sized to the page box with `viewBox="0 0 W H"` in CSS pixels; size tracked with ResizeObserver). In this story, cloud comments are drawn as a dashed rectangle from `percentToPx` of x, y, width, height. US-052 replaces the rectangle with the scalloped path.
- **Pin layer:** a 24 px circle with the display number at `left: x%`, `top: y%`, `transform: translate(-50%, -50%)`. When multiple pins on a page lie within `2%` percent distance of one another (starting value chosen by us, tunable after usability testing), group them into a single numbered cluster badge showing the member count (clicking selects/cycles or expands the group cleanly). Colours (neutral palette, ASSUMED): AI comment purple, user comment blue, resolved or dismissed grey at 50 % opacity. The selected item gets a ring. Click → `onSelect(id)`. Cloud comments also get a number badge at their top-left corner.
### Pure functions (add to `features/viewer2d/geometry.ts` from US-040)
- `percentToPx(p, size) = p / 100 * size`.
- `boxToPx({x_percent, y_percent, width_percent, height_percent}, W, H) → {x, y, w, h}`.
- `clusterPins(comments, thresholdPct = 2)` → groups pin comments within `thresholdPct` distance (default `2%`, starting value chosen by us, tunable after usability testing) into cluster descriptors (`center`, `items[]`, `count`).

## Acceptance criteria
1. Given a pin at (50, 25) on a page rendered at 800×1000 px, its centre is at (400, 250) px; at 1600×2000 px it is at (800, 500).
2. Given a cloud (10, 10, 20, 10) on an 800×1000 page, a dashed rectangle at x=80, y=100, w=160, h=100 px is drawn.
3. Resolved comments render grey.
4. Clicking a pin calls `onSelect` with its id.
5. Two or more pins placed within `2%` distance collapse into a numbered cluster badge displaying the count.

## Out of scope
Creating pins or clouds (US-051, US-052); dragging pins to reposition (US-051); scalloped cloud paths (US-052); sidebar and numbering rules (US-053).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-042-01 | unit | `percentToPx(50, 800)` | 400 |
| TC-042-02 | unit | `boxToPx({10,10,20,10}, 800, 1000)` | `{x:80,y:100,w:160,h:100}` |
| TC-042-03 | component | 2 pins | styles `left: 50%` etc.; numbers shown |
| TC-042-04 | component | resolved comment | grey class |
| TC-042-05 | component | click pin | `onSelect` called with id |
| TC-042-06 | component | cloud comment | `<rect>` with the computed size |
| TC-042-07 | unit / component | two pins `< 2%` apart vs `>= 2%` apart | `< 2%` renders one cluster badge showing `2`; `>= 2%` renders two pins |

## Agent hints
1. Unit tests in `geometry.test.ts`, component tests in `Overlay.test.tsx`; write them first.
2. Implement the functions, then the component; mount it in `PdfPage.tsx`, fed by `useComments(versionId)` (US-050) filtered by page. If US-050 isn't done yet, use MSW fixtures in tests only.
- Files: src/features/viewer2d/geometry.ts, Overlay.tsx, PdfPage.tsx.
- Avoid: copying vendor code; storing pixels.
- Verify: `cd frontend && npm run test -- src/features/viewer2d`.

## Dependencies
US-040, US-050.

## Context pack
- this story; frontend/src/features/viewer2d/PdfPage.tsx, geometry.ts
