# EPIC-13 Sharing and containers

Product: both (US-123 is A only)

## Goal
Let users share files with teammates, and group files into packages (a 3D model with its drawings) and binders (multi-sheet drawing sets). Add revision compare. All five stories wait for live captures or a decision. This epic only records what is known and what must be captured.

## Scope
**In (once unblocked):** per-file access for teammates; link sharing (only if OQ-08 allows it); packages with approval counts; binders that split PDFs of more than 10 pages into sheets; side-by-side or overlay compare of two versions.
**Out:** external supplier portals, RFQ/quote workflows (P2 §2.10 payloads are doubtful, see `docs/replica-plan.md` §1.1), upload requests (`/api/upload-requests/`), public API.

## Stories in build order
| ID | Title | Status | Unblocked by |
|---|---|---|---|
| US-120 | Share a file with teammates | BLOCKED-BY-DATA | capture G10 |
| US-121 | Link sharing and guest view | DECISION-NEEDED | OQ-08, then capture G10 |
| US-122 | Packages (model + drawings) | BLOCKED-BY-DATA | capture G11 (packages) |
| US-123 | Binders (multi-sheet sets) | BLOCKED-BY-DATA | captures G4 step 4, G11 (binders) |
| US-124 | Revision compare | BLOCKED-BY-DATA | capture G3 step 5 / G11 step 7 |

## Exit criteria
1. Each story has been moved to READY (with the captured payloads inlined) or explicitly descoped in `plan/04-open-questions/decisions-log.md`.
2. Stories that became READY are DONE per `plan/05-agent-guides/definition-of-done.md`.
3. Sharing never exposes another team's files (covered by US-133).

## How to unblock a story
1. Do the capture steps listed in the story, following the protocol in `docs/replica-plan.md` §5.0 (HAR with content, screenshots, redaction).
2. Save the captures in `evidence/captures/<gap-id>/`.
3. A planner rewrites the story: adds the API contract to `plan/01-architecture/api-catalogue.md`, the fields to `data-model.md`, then sets Status to READY.
