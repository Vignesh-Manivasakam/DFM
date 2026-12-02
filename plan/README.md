# Plan: merged 2D drawing review + 3D model review

Planning output of Phase 2 (2026-11-07). Foundation (`EPIC-01`, `US-001..007`) is implemented in code; remaining epics build in order from `02-epics/backlog.md`.
**Product A** = 2D drawing review, **Product B** = 3D model review; both are lines of the same reference vendor, merged into one internal app.

## Reading order
1. `00-overview/scope-and-goals.md`: what's in, out and waiting.
2. `00-overview/assumptions-and-confidence.md`: how much the evidence can be trusted, assumptions, data gaps.
3. `01-architecture/tech-stack.md`: decision records (DR-01 … DR-18).
4. `01-architecture/architecture.md`: components, boundaries, data flows, repo layout, patterns to copy.
5. `01-architecture/data-model.md` and `01-architecture/api-catalogue.md`: the only allowed fields and endpoints.
6. `01-architecture/hardware-and-models.md`: local vs frontier model per AI feature on the 16 GB GPU.
7. `02-epics/backlog.md`: all 96 stories with status, size and dependencies, in build order.
8. `03-testing/`: test strategy, traceability matrix, manual parity checklist.
9. `04-open-questions/`: questions for the product owner and the decisions log.
10. `05-agent-guides/`: story template and definition of done.

## Folder map
```
00-overview/        scope, assumptions, confidence
01-architecture/    tech stack, architecture, data model, API catalogue, hardware and models
02-epics/           backlog.md + EPIC-01 … EPIC-16, each with epic.md and stories/US-###-*.md
03-testing/         test-strategy.md, traceability-matrix.md, parity-checklist.md
04-open-questions/  open-questions.md, decisions-log.md
05-agent-guides/    story-template.md, definition-of-done.md
```

## Status at a glance
- 16 epics, 96 stories: **7 DONE**, **75 READY**, **10 BLOCKED-BY-DATA**, **3 DECISION-NEEDED**, **1 OUT-OF-SCOPE**.
- First milestones: M1 login and shell (US-013) → M2 view a PDF (US-040) → M3 manual 2D review (US-055) → M4 AI review end to end (US-073) → M5 3D view and face comments (US-113).

## How to pick up a story
1. Open `02-epics/backlog.md`. Take the first story with status READY (R) whose dependencies are all DONE.
2. Open that story file only, plus the files listed in its **Context pack**.
3. Follow `CLAUDE.md` (Claude) or `AGENTS.md` (other agents) §6: tests first, agent hints in order, verify commands, check acceptance criteria one by one.
4. Finish per `05-agent-guides/definition-of-done.md`: set the story Status to DONE, update the traceability matrix, log assumptions as open questions.
5. BLOCKED-BY-DATA stories list exact capture steps for the product owner; DECISION-NEEDED stories name the open question to answer.

## Recommended start
- **US-001** (backend skeleton) is the first story. In parallel, a second person or agent can start **US-142** (3D face packaging spike) right after US-001.
- Product owner, before EPIC-08 and EPIC-11: answer OQ-02, OQ-03, OQ-04; capture G7; assemble the evaluation set (EPIC-15).

## Evidence sources (read-only, third-party data)
`../CLEARHANDOFF_REPLICATION_ARCHITECTURE_REPORT.md` (P1), `../AUTHENTICATED_FEATURES_ARCHITECTURE_REPORT.md` (P2), `../LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md` (P3), `../docs/replica-plan.md` (RP, Phase 1), `../docs/EMPIRICAL_GAP_REMEDIATION_REPORT.md` (E), `../evidence/` (EV raw captures).
