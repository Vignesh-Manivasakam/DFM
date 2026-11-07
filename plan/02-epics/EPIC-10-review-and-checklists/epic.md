# EPIC-10 Human review and checklists

Product: both (A 2D drawing review, B 3D model review)

## Goal
Let people record a review decision on a version (approve, request changes, comment) next to the AI's recommendation, and let teams define checklists that reviewers tick off on a version.

## Scope
**In**
- Human review decisions on a version, listed with the AI decision created by US-072 (US-090).
- Version `review_status` derived from the latest human decision (US-090).
- Checklist templates per team, for drawings and 3D CAD, with a settings page (US-092).
- Attaching one checklist to a version and ticking items (US-093).

**Out (or blocked)**
- Review requests to teammates: BLOCKED-BY-DATA, capture G11 (US-091).
- Email notification on a new review: BLOCKED-BY-DATA, capture G13 (US-094).
- Replies and reactions on review decisions: the fields exist (O), but there is no story yet. Logged as a suggested open question.
- Linking comments to checklist items (`Comment.checklist_item`, O field, meaning unknown).

## Stories in build order
| ID | Title | Status | Size | Depends on |
|---|---|---|---|---|
| US-090 | Human review decision on a version | READY | M | US-072 |
| US-092 | Checklist templates and settings page | READY | M | US-021, US-013 |
| US-093 | Checklist on a version with ticks | READY | M | US-092, US-040 |
| US-091 | Review requests to teammates | BLOCKED-BY-DATA (G11) | M | US-090 |
| US-094 | Email notification on new review | BLOCKED-BY-DATA (G13) | S | US-090 |

US-092 can start in parallel with US-090: it depends only on EPIC-02/03.

## Exit criteria
1. A member can approve, request changes, or comment on a version. The decision shows in the viewer sidebar, under the AI decision, with author and time.
2. The version's `review_status` equals the latest human decision; AI decisions never change it.
3. An admin or member can create, edit and delete checklists on the Drawings and 3D CAD tabs of `/checklists`.
4. A reviewer can attach a checklist to a version, tick items, and see who ticked each item. Ticks survive a page reload.
5. Billing admins can't do any of the above (403), and other teams' objects return 404.
6. All TC-090-*, TC-092-*, TC-093-* tests pass.

## Runnable milestone
After US-093: open a reviewed drawing, see the AI decision, record a human approval, attach the "Release check" checklist and tick its items.
