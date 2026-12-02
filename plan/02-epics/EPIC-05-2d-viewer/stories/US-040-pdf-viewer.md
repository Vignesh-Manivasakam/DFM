# US-040 2D viewer: render PDF pages, page navigation, zoom
Epic: EPIC-05 2D viewer / Product: A / Status: READY
Suggested model tier: frontier-recommended — pdf.js worker setup, device-pixel-ratio scaling and render cancellation are easy to get subtly wrong.
Size: M

## Story
As a reviewer, I want to open a drawing and read it at any zoom level, so that I can inspect small dimensions and symbols.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Viewer route `/files/<id>` (singular) | E §1.2; EV settings routes probe (`/files/<id>` → "Drawing not found" for a draft id) | OBSERVED | High |
| pdf.js renders to a canvas scaled by `devicePixelRatio`; text layer above; SVG and pin layers on top | P1 §3.2 | OBSERVED (bundle reconstruction) | Medium |
| Page canvas on a grey background, white page, toolbar row above | EV `authenticated_drawing_viewer_detailed.png` | OBSERVED | High |
| Viewer file comes from our authenticated endpoint | US-038; DR-07 | plan decision | — |

## Detailed requirements
### Route and data
`/files/:id` → `useReviewFile(id)` (`GET /api/files/<id>/`). Version shown = `?version=<uuid>` or `latest_version`. If `file.kind === "model"`, render the 3D viewer placeholder ("3D viewer comes in EPIC-12") — US-110 replaces it. 404 → "File not found" page with link back.
### Rendering (`features/viewer2d/PdfViewer.tsx`)
- Load `GET /api/versions/<id>/file/` with `pdfjs-dist`; bundle the worker (`new URL('pdfjs-dist/build/pdf.worker.min.mjs', import.meta.url)`) and `pdfjs-dist` WASM / standard font / CMap assets via local Vite static imports or copied asset dirs (offline/internal network safety — zero external CDN fetches).
- Render pages stacked vertically with 16 px gaps (all pages, lazily: render a page when within one viewport of view, using IntersectionObserver).
- Canvas pixel size = CSS size × `window.devicePixelRatio`; CSS size = page viewport at the current scale.
- Each page sits in a wrapper `div` with `position: relative` and `data-page={n}`; the overlay layer (US-042) is an absolutely positioned child covering exactly the canvas box.
- Cancel in-flight render tasks when scale changes.
- Text layer: not required in v1 [ASSUMED]; leave a TODO comment-free slot.
### Controls
- Zoom: "−", percentage label, "+", "Fit width" (default), Ctrl+wheel zoom. Range 25 %–400 %, steps of 25 %.
- Page indicator "Page n / N" with previous/next buttons; updates while scrolling (page with largest visible area).
- States: loading spinner; conversion pending (US-037 component); error "Could not load the drawing" + retry.

## Acceptance criteria
1. Given a 3-page PDF, the viewer shows 3 pages and "Page 1 / 3".
2. Clicking next scrolls to page 2 and the indicator updates.
3. Zooming to 200 % doubles the page CSS width; canvas resolution follows `devicePixelRatio` (no blur).
4. "Fit width" makes the page width equal to the container width minus padding.
5. A 404 file id shows the not-found page.
6. A model file shows the 3D placeholder instead of trying pdf.js.
7. Production Vite build bundles pdf.js worker and WASM/CMap assets locally with zero external CDN requests.

## Out of scope
Header and version switcher (US-041), overlay (US-042), comment tools (EPIC-06).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-040-01 | unit | `computeCanvasSize({w:600,h:400}, scale 2, dpr 2)` | css 1200×800, pixels 2400×1600 |
| TC-040-02 | unit | `clampZoom(5)` / `(0.1)` | 4 / 0.25 |
| TC-040-03 | unit | `nextZoom(1.0, +1)` | 1.25 |
| TC-040-04 | component | mock pdf.js with 3 pages | 3 page wrappers, indicator "1 / 3" |
| TC-040-05 | component | MSW 404 | not-found message |
| TC-040-06 | e2e | open seeded 3-page PDF, next page, zoom in | indicator 2/3, zoom label 125 % |
| TC-040-07 | build / unit | Vite build + pdf.js asset URL config | worker and WASM/CMap URLs resolve to local bundled assets (no CDN URL) |

## Agent hints
1. Write unit tests for pure helpers in `features/viewer2d/geometry.ts` first; then component tests with pdf.js mocked (`vi.mock('pdfjs-dist')`).
2. Build `ViewerPage.tsx` (route), `PdfViewer.tsx`, `PdfPage.tsx`, `geometry.ts`.
- Files: src/features/viewer2d/ViewerPage.tsx, PdfViewer.tsx, PdfPage.tsx, geometry.ts, src/routes.tsx.
- Avoid: react-pdf wrapper libraries (direct pdf.js gives control over the overlay box); rendering all pages eagerly for big files.
- Verify: `cd frontend && npm run test -- src/features/viewer2d`; `npx playwright test e2e/viewer2d.spec.ts`.
- Stop if: the pdf.js worker fails to load under Vite — log the error and the version in an OQ instead of switching libraries.

## Dependencies
US-038, US-032.

## Context pack
- this story; plan/01-architecture/architecture.md §3 rule 6; frontend/src/api/useFiles.ts
