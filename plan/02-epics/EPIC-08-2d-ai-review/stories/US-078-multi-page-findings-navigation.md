# US-078 Multi-page findings navigation
Epic: EPIC-08 2D AI review / Product: A / Status: READY
Suggested model tier: small-ok — UI wiring between sidebar and viewer.
Size: S

## Story
As an engineer reviewing a multi-page drawing, I want to jump from a finding to its page and step through findings, so that I don't hunt for pins.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Findings carry `page` (1-based) | P1 §2.9; P3 §2.3 | OBSERVED | High |
| Multi-page review behaviour in the vendor UI | — | Unknown (capture G3 step 1, 3-page PDF) | — |
| Navigation design (group by page, next/previous) | — | ASSUMED | — |

## Detailed requirements
- Sidebar (US-053) groups comments by page with headers "Page 2 (3)" when the version has more than one page.
- Selecting a comment on another page scrolls the viewer so that the pin is centred and briefly pulses it (CSS animation 1 s).
- Keyboard: `J` / `K` (or buttons "Next"/"Previous" at the sidebar top) move the selection through the currently filtered comments in display order, crossing pages.
- The page indicator (US-040) updates after the jump.
- Viewer API: `PdfViewer` exposes `scrollToPoint(page, x_percent, y_percent)` via a ref.

## Acceptance criteria
1. Given findings on pages 1 and 3, the sidebar shows two page groups.
2. Clicking a page-3 finding scrolls to page 3 with the pin in view and pulsing.
3. Pressing `J` on the last page-1 finding selects the first page-3 finding.
4. Single-page drawings show no page headers.

## Out of scope
Thumbnails panel.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-078-01 | unit | `groupByPage(comments)` | ordered groups |
| TC-078-02 | unit | `nextIndex(list, i)` at end | stays at end |
| TC-078-03 | component | click page-3 comment | `scrollToPoint(3, x, y)` called |
| TC-078-04 | component | press J | selection moves |
| TC-078-05 | e2e | 3-page fixture with fake findings on pages 1 and 3 | page indicator shows 3/3 after click |

## Agent hints
1. Pure helpers in `features/comments/selection.ts` (from US-053) — extend, with tests first.
- Files: src/features/comments/selection.ts, CommentsSidebar.tsx, src/features/viewer2d/PdfViewer.tsx, ViewerPage.tsx.
- Verify: `cd frontend && npm run test -- src/features/comments src/features/viewer2d`.

## Dependencies
US-073.

## Context pack
- this story; frontend/src/features/comments/CommentsSidebar.tsx, selection.ts; frontend/src/features/viewer2d/PdfViewer.tsx
