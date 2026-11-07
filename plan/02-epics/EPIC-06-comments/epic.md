# EPIC-06 Comments

Product: both. Most stories are 2D-first; the data model and sidebar are reused by Product B (EPIC-12).

## Goal
Reviewers can pin comments and revision clouds on a drawing, discuss them in threads, react, resolve or reopen them, edit or delete their own, and export an annotated PDF. This is a complete manual review without any AI.

## Scope
**In:** Comment and Reply models; the list API; pin and cloud creation; comments sidebar; replies; resolve/reopen; edit/delete own; reactions; annotated PDF export.
**Out:** AI findings creation (US-072), feedback and dismiss (US-074), `@pen` (US-076), 3D anchors UI (US-112), carrying comments to new versions (US-058, blocked), sharing with guests (EPIC-13).

## Stories in build order
| ID | Title | Status | Size | Depends on |
|---|---|---|---|---|
| US-050 | Comment and reply models, list comments API | READY | M | US-030 |
| US-051 | Pin tool: create a pin comment | READY | M | US-050, US-042 |
| US-052 | Cloud tool: drag to create a revision cloud | READY | M | US-051 |
| US-053 | Comments sidebar with filters and selection | READY | M | US-050, US-042 |
| US-054 | Threaded replies | READY | S | US-053 |
| US-055 | Resolve and reopen comments | READY | S | US-053 |
| US-056 | Edit and delete own comments and replies | READY | S | US-053 |
| US-057 | Emoji reactions on comments and replies | READY | S | US-054 |
| US-058 | Carry open comments to a new version | BLOCKED-BY-DATA (G3 step 5) | M | US-036, US-053 |
| US-059 | Annotated PDF export | READY | M | US-053, US-038 |

US-042 (overlay) is in EPIC-05 and must be done before US-051 and US-053.

## Exit criteria
1. All READY stories are DONE, with their tests passing.
2. E2E `frontend/e2e/comments.spec.ts` passes: upload a PDF → place a pin → place a cloud → reply → react → resolve → reopen → export the annotated PDF.
3. Permission tests pass: another team's comment → 404; a `billing_admin` creating a comment → 403; editing someone else's comment → 403.
4. Milestone **M3** (backlog §2) is reached: a manual 2D review with pins, clouds, replies and resolve.

## Runnable milestone
After US-053, a user can open a drawing, click to add pins and see them listed in the sidebar. Each later story adds one visible capability.
