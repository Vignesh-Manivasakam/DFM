# EPIC-13 Sharing and containers

Product: both (US-123 is A only)

## Goal
Let users share files with teammates, and group files into packages (a 3D model with its drawings) and sheet sets (multi-sheet drawing sets). Add revision compare.

## Scope
**In:** per-file access for teammates (`US-120`); packages with approval counts (`US-122`); sheet sets that split PDFs of more than `SHEET_SET_PAGE_THRESHOLD` pages into individual sheets (`US-123`); side-by-side or overlay compare of two versions (`US-124`, `DECISION-NEEDED`). Link sharing / guest access (`US-121`) is out of scope per `D-30`.
**Out:** external supplier portals, RFQ/quote workflows (P2 §2.10 payloads are doubtful, see `docs/replica-plan.md` §1.1), upload requests (`/api/upload-requests/`), public API.

## Stories in build order
| ID | Title | Status | Unblocked by |
|---|---|---|---|
| US-120 | Share a file with teammates | READY (D-30) | same-team access list |
| US-121 | Link sharing and guest view | DECISION-NEEDED | OQ-08, then capture G10 |
| US-122 | Packages (model + drawings) | READY | model + drawings release package |
| US-123 | Sheet sets (multi-sheet sets) | READY | multi-page PDF split into sheets |
| US-124 | Revision compare | DECISION-NEEDED | OQ-21 |

## Exit criteria
1. Each story has been moved to READY (with the captured payloads inlined) or explicitly descoped in `plan/04-open-questions/decisions-log.md`.
2. Stories that became READY are DONE per `plan/05-agent-guides/definition-of-done.md`.
3. Sharing never exposes another team's files (covered by US-133).

## How to unblock a story
1. Do the capture steps listed in the story, following the protocol in `docs/replica-plan.md` §5.0 (HAR with content, screenshots, redaction).
2. Save the captures in `evidence/captures/<gap-id>/`.
3. A planner rewrites the story: adds the API contract to `plan/01-architecture/api-catalogue.md`, the fields to `data-model.md`, then sets Status to READY.
