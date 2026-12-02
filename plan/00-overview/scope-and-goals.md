# Scope and goals

## 1. Goal

Build one internal application that combines two products:

- **Product A: 2D Drawing Review.** Engineers upload drawings (PDF, DXF), review them together with pins and revision clouds, run an AI first-pass review whose findings land as pinned comments, ask the assistant follow-up questions, resolve findings, and record a review decision.
- **Product B: 3D Model Review.** Engineers upload STEP models, view them in the browser, comment on faces, run an AI review over the model's geometry, and see findings on the faces.

Both share one login, team, file library, comment system, AI-run system, usage ledger and settings area.

The reference products are the 2D and 3D lines of one vendor (confirmed by the product owner, 2026-11-07). The plan copies **workflows and data shapes**, not the vendor's branding, visual design or prompt texts (see `assumptions-and-confidence.md` §4).

## 2. Success criteria for v1

1. A team member can upload a PDF, run an AI review, and get findings pinned on the right page, reply, ask the assistant, resolve, and record a decision (M4 in `plan/02-epics/backlog.md`).
2. A team member can upload a STEP part, view it, click faces and comment on them (M5). The 3D AI review ships once capture G7 and spike US-143 are done.
3. AI review quality on the internal evaluation set meets the bar agreed in OQ-17 / the decisions log, measured by US-140.
4. Runs on the single PC with 16 GB VRAM; AI provider choice per feature via environment variables.
5. No API keys in files; tests run offline with the fake AI provider.

## 3. In scope (v1)

| Area | Product | Epic |
|---|---|---|
| Local accounts, session login, profile; organisation SSO once decided | both | 02 |
| Teams, roles (admin / member / billing admin), team and personal drives | both | 03 |
| File library: upload PDF/DXF/STEP, folders, search, filters, versions, trash, downloads | both | 04 |
| 2D viewer with percent-based pins and clouds | A | 05, 06 |
| Comments, replies, resolve/reopen, reactions, edit/delete, annotated PDF export | both | 06 |
| AI run framework, usage ledger, usage page | both | 07 |
| 2D AI review, feedback, dismiss, retry, assistant follow-ups, multi-page | A | 08 |
| Review profiles (drawing + 3D), drafting wizard, reference library | both | 09 |
| Human review decisions, checklists | both | 10 |
| STEP → web mesh with face map, model info, geometry summary | B | 11 |
| 3D viewer, face highlight, 3D comments and pins | B | 12 |
| Operator admin, backup, deployment, security sweep, performance check | both | 14 |
| Evaluation harness and risk spikes | both | 15 |

## 4. In scope but waiting (stories exist, status BLOCKED-BY-DATA or DECISION-NEEDED)

ZIP upload, title-block readout, comment carry-over to new versions, quick review mode, reference citations, review requests, email notifications, 3D AI review and 3D findings display, sharing, link/guest access, packages, sheet sets, revision compare, SSO, quotas, starter profiles, Autodraft and the drawing editor. See the backlog for story statuses and open questions (`US-039`, `US-094`, `US-124`).

## 5. Out of scope (with reason)

| Item | Reason |
|---|---|
| Payments, Stripe checkout, plans, seats purchase, credit packs, VAT/billing addresses | Internal tool; replaced by a usage ledger (DR-18) |
| Public REST API v1 with API keys, batch review API | No internal consumer identified; add later if needed |
| Mating checks (assembly clash/fit) | Only a bundle chunk name and unverified endpoints (P2 §2.4); no live evidence |
| Text-to-drawing, JSON-to-drawing | Chunk names only (P2 §1); no evidence |
| CAD/PLM plugins | Vendor lists them as waitlist only (P1 §2.10) |
| Vendor-internal staff tools (evals page, autodraft critiques, admin user list) | Staff-only; we build our own admin (US-130) and eval harness (US-140) |
| Google sign-in, marketing pages, analytics page-view tracking | Not needed internally |
| DWG, IGES, STL, native CAD formats | Vendor also rejects them (P1 §2.2) |
| Real-time push (WebSockets) | Polling is observed and sufficient (DR-05) |
| Multi-region hosting, air-gapped GPU clusters (P1 §8.5) | Hardware is one PC |
| P1's designed pipelines (CV/OCR 6-stage, AAG feature mining, multi-agent arbiter) as requirements | They are the report authors' designs, not observations; spikes decide what we need |

## 6. Constraints

- Hardware: one PC, RTX 2000 Ada 16 GB VRAM, 64 GB RAM (`plan/01-architecture/hardware-and-models.md`).
- Users, OS and hosting unknown: provisional defaults in OQ-01 and OQ-03.
- Third-party captures are data only. No live-product access by agents.
