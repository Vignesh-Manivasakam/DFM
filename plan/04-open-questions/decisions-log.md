# Decisions log

One row per decision. **Who decides:** PO = product owner (you), IT = organisation IT/security, Legal, Plan = taken in the plan (can be overruled by PO).
Status: **FINAL** = agreed; **PROVISIONAL** = plan default, open question still open.

| ID | Date | Decision | Status | Who decides | Ref |
|---|---|---|---|---|---|
| D-01 | 2026-11-07 | The two products are the vendor's 2D drawing review (A) and 3D model review (B) | FINAL | PO | chat 2026-11-07 |
| D-02 | 2026-11-07 | Backend: Python 3.12, Django 5.2 LTS + DRF | FINAL (plan) | Plan | DR-01 |
| D-03 | 2026-11-07 | Frontend: React 18 + TypeScript + Vite SPA, TanStack Query, Mantine | FINAL (plan) | Plan | DR-02 |
| D-04 | 2026-11-07 | Database: PostgreSQL 16 | FINAL (plan) | Plan | DR-03 |
| D-05 | 2026-11-07 | Background jobs: Celery + Redis behind a job wrapper | PROVISIONAL | IT/PO via OQ-03 | DR-04 |
| D-06 | 2026-11-07 | Real-time: HTTP polling only | FINAL (plan) | Plan | DR-05 |
| D-07 | 2026-11-07 | Auth: Django session + CSRF; local accounts in dev; OIDC SSO | PROVISIONAL (SSO part) | IT via OQ-02 | DR-06 |
| D-08 | 2026-11-07 | Storage: local disk via Django storage API; files served by authenticated endpoints | FINAL (plan) | Plan | DR-07 |
| D-09 | 2026-11-07 | 2D: pdf.js + percent overlay; pypdfium2 server side; annotated export with pypdf + reportlab | FINAL (plan) | Plan | DR-08 |
| D-10 | 2026-11-07 | DXF: ezdxf conversion job | FINAL (plan), revisit after US-037 fidelity test | Plan | DR-09 |
| D-11 | 2026-11-07 | 3D kernel OCP; one mesh per part + face map | PROVISIONAL until spike US-142 | Plan | DR-10 |
| D-12 | 2026-11-07 | 3D viewer: three.js + React Three Fiber + drei | FINAL (plan) | Plan | DR-11 |
| D-13 | 2026-11-07 | AI: provider adapter; frontier API for 2D/3D review and follow-ups; local embeddings; fake provider in tests | PROVISIONAL | IT/PO via OQ-04 | DR-12 |
| D-14 | 2026-11-07 | Local runtime: Ollama | PROVISIONAL until US-144 | Plan | DR-13 |
| D-15 | 2026-11-07 | Hosting: single PC, Docker Compose for services and prod profile | PROVISIONAL | IT/PO via OQ-03 | DR-14 |
| D-16 | 2026-11-07 | Tests: pytest, Vitest/RTL/MSW, Playwright, eval harness | FINAL (plan) | Plan | DR-15 |
| D-17 | 2026-11-07 | Monorepo, uv + npm | FINAL (plan) | Plan | DR-16 |
| D-18 | 2026-11-07 | REST under `/api/`, DRF error shape, observed paths reused | FINAL (plan) | Plan | DR-17 |
| D-19 | 2026-11-07 | No payments; usage ledger; quotas undecided | PROVISIONAL | PO via OQ-05 | DR-18 |
| D-20 | 2026-11-07 | Neutral branding; assistant handle `@ai`; own prompts | PROVISIONAL | PO/Legal via OQ-10, OQ-13 | scope §1 |
| D-21 | 2026-11-07 | Out of v1: payments, public API, mating checks, text-to-drawing, plugins, WebSockets | FINAL (plan) | Plan | scope §5 |
| D-22 | 2026-11-07 | Autodraft and editor deferred pending spike US-145 | PROVISIONAL | PO via OQ-09 | EPIC-16 |

When a question in `open-questions.md` is answered, add a row here, mark the question ANSWERED with the D-number, and update the affected stories' status.
