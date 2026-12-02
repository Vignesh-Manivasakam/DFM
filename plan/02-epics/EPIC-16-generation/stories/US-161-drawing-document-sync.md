# US-161 Drawing document model and versioned sync
Epic: EPIC-16 Generation / Product: B / Status: READY (D-31, pending US-145)
Suggested model tier: frontier-recommended — concurrency and patch semantics.
Size: M

## Story
As a designer, I want my drawing document saved as a versioned JSON with small change sets, so that edits are safe and can be synchronised.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Sync request `{base_version: 0, changes: [{path: ["pages", {"id": "<page>"}, "titleBlock", "name"], value: "Bracket Plate"}]}` → `{version: 1, updated_at}` | P3 §2.7 | OBSERVED | High |
| `GET /api/drawing-documents/{id}/state/?since=<v>` → `{version, presence: []}`, polled repeatedly | P3 §2.7; EV perf entries | OBSERVED | High |
| Document detail `{id, name, document{pages[{id, views, elements, titleBlock, constraints, constraintsVersion}], settings}, version, my_role}` | EV draft editor queries; E §2.5 | OBSERVED | High |
| Behaviour on stale `base_version` (reject? merge?) | — | Unknown (capture G9 step 3) | — |
| Vendor calls it CRDT/OT | P2 §2.5 | report's interpretation, not evidence | Low |

## Decision needed (OQ-09)
Only relevant if the editor is in scope.

## Capture steps (if approved; G9)
1. Open the same vendor draft in two tabs; edit the same title-block field in both within 5 s; save HAR of both tabs (`G09-conflict-tab1.har`, `-tab2.har`).
2. Copy the sync responses (look for 409 or merged versions) and the next `state?since=` responses (look at `presence` and any `changes`).

## Provisional requirements
- `DrawingDocument(id, team, drive, name, document JSONB, version int, created_by)`; path-addressed changes where list items are addressed by `{"id": ...}`; reject when `base_version != version` (409) until the capture shows otherwise.

## Acceptance criteria
After the decision and capture.

## Out of scope
Multi-user live cursors; offline editing.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-161-01 | unit | apply observed change to the observed document | titleBlock.name updated, version 1 |

## Agent hints
- Approved to try in v1 per `D-31`, gated on spike `US-145` passing feasibility.

## Dependencies
US-030, US-145; decision D-31; capture G9.

## Context pack
- this story; EPIC-16 epic.md
