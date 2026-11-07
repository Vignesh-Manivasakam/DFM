# US-053 Comments sidebar with filters and selection
Epic: EPIC-06 Comments / Product: both / Status: READY
Suggested model tier: small-ok — a list component with local filter state and shared selection.
Size: M

## Story
As a reviewer, I want a sidebar that lists every comment on the version, filtered by status, and linked to the pins, so that I can work through comments one by one.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| A comments panel opened from a header button with a count badge ("1") | EV screenshots `authenticated_drawing_viewer_detailed.png` (button with count at top right), `authenticated_drawing_comments_sidebar.png` | OBSERVED | Medium |
| Comment fields shown: text, source, confidence, suggested fix, author, status | EV comment object | OBSERVED | High |
| `open_comment_count` on the version | EV drawing detail | OBSERVED | High |
| Filter values Open / Resolved / All; Dismissed shown under All | status enum P1 §2.9 | INFERRED | Medium |
| Selecting a list item highlights its pin and vice versa | P1 §6.1 (hover finding highlights face, described for 3D); RP §3 | INFERRED | Medium |
| Layout (right side panel, card per comment) | screenshot | OBSERVED | Low |

## Detailed requirements
### UI (`frontend/src/features/comments/CommentsSidebar.tsx`)
- Header button "Comments" with the number of open comments; it toggles the sidebar (open by default when the version has comments) [INFERRED].
- Filter segmented control: **Open** (default), **Resolved**, **All**.
- Each card: number (1-based by `created_at` order among all comments of the version, so the pin number stays stable across filters) [ASSUMED], author name or "AI" for `source="ai"`, relative time, page ("p. 2"), text (first 3 lines, expand on click), and for AI comments: a confidence badge (High/Medium/Low) and "Suggested fix" text [OBSERVED fields].
- Status chip for resolved/dismissed.
- Clicking a card sets `selectedCommentId` in a shared store (`features/comments/selection.ts`, a small React context); the viewer scrolls to the page and the pin gets a highlight ring. Clicking a pin selects its card and scrolls it into view.
- States: loading (skeleton cards), empty ("No comments yet. Use the comment tool to add one." / per filter: "No open comments."), error ("Couldn't load comments." + Retry).
- The component receives `versionId` and renders for both 2D and 3D viewers (no 2D-specific imports) [architecture: reused by US-113].
- Strings in `features/comments/strings.ts`.
### API
Uses `GET /api/comments/?version=` (US-050). No new endpoints.
### Permissions
Same as US-050.

## Acceptance criteria
1. Given 3 open and 1 resolved comment, when the sidebar opens, then 3 cards show under Open, 1 under Resolved, 4 under All.
2. Given an AI comment, then its card shows "AI", the confidence badge, and the suggested fix.
3. Given I click card #2, then pin #2 is highlighted and its page is visible.
4. Given I click pin #3, then card #3 is selected and scrolled into view.
5. Given the API fails, then an error message with a Retry button is shown, and Retry refetches.
6. Given no comments, then the empty message is shown.
7. Given the header badge, then it shows the number of open comments.

## Out of scope
- Replies, resolve buttons, edit/delete, reactions (US-054–US-057). Feedback and dismiss (US-074). Sorting options.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-053-01 | component | MSW: 3 open + 1 resolved | counts per filter as AC1 |
| TC-053-02 | component | AI comment fixture | "AI", "High", suggested fix visible |
| TC-053-03 | component | click card | `selectedCommentId` set (spy on context) |
| TC-053-04 | component | set selection externally | card has `aria-selected="true"` |
| TC-053-05 | component | MSW 500 then 200 | error then list after Retry |
| TC-053-06 | component | empty list | empty text |
| TC-053-07 | unit | `numberComments(list)` | numbers by created_at, independent of filter |
| TC-053-08 | e2e | upload PDF, add pin, open sidebar | card visible with number 1 |

## Agent hints
1. Write component tests with MSW fixtures built from the observed comment JSON in US-050.
2. Create `selection.ts` (context + `useSelection()`), `numberComments()` in `features/comments/numbering.ts`.
3. Build `CommentsSidebar.tsx` and `CommentCard.tsx` with Mantine `SegmentedControl`, `Card`, `Badge`, `Skeleton`.
4. Wire into the 2D viewer page and the overlay (highlight ring for the selected pin, click → select).
5. Add e2e step to `frontend/e2e/comments.spec.ts`.
- Files: `frontend/src/features/comments/{CommentsSidebar.tsx,CommentCard.tsx,selection.ts,numbering.ts,strings.ts}` (+ tests); small edit in the viewer page and overlay.
- Pattern to copy: US-032 file list (loading/empty/error states).
- Avoid: separate fetching inside each card; numbering by filtered index; importing pdf.js in the sidebar.
- Verify: `cd frontend && npm run test -- src/features/comments`; `npx playwright test e2e/comments.spec.ts`; lint and typecheck.
- Stop if the viewer page has no place for a right-side panel; log a question about layout.

## Dependencies
- Stories: US-050, US-042.
- Data or decisions: none.

## Context pack
- this story file
- US-050 (observed comment JSON)
- frontend/src/api/useComments.ts, frontend/src/features/viewer2d/
