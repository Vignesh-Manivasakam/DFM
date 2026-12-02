# Decisions log

One row per decision. **Who decides:** PO = product owner (you), IT = organisation IT/security, Legal, Plan = taken in the plan (can be overruled by PO).
Status: **FINAL** = agreed; **PROVISIONAL** = plan default, open question still open.

| ID | Date | Decision | Status | Who decides | Ref |
|---|---|---|---|---|---|
| D-01 | 2026-11-07 | The two products are the vendor's 2D drawing review (A) and 3D model review (B) | FINAL | PO | chat 2026-11-07 |
| D-02 | 2026-11-07 | Backend: Python 3.12, Django 5.2 LTS + DRF | FINAL (plan) | Plan | DR-01 |
| D-03 | 2026-11-07 | Frontend: React 18 + TypeScript + Vite SPA, TanStack Query, Mantine | FINAL (plan) | Plan | DR-02 |
| D-04 | 2026-11-07 | Database: PostgreSQL 16 | FINAL (plan) | Plan | DR-03 |
| D-05 | 2026-11-07 | Background jobs: Celery + Redis behind a job wrapper | FINAL | PO via OQ-03 | DR-04, D-25 |
| D-06 | 2026-11-07 | Real-time: HTTP polling only | FINAL (plan) | Plan | DR-05 |
| D-07 | 2026-11-07 | Auth: Django session + CSRF; local accounts in dev; Microsoft Entra ID / SSO for production | FINAL | PO via OQ-02 | DR-06, D-24 |
| D-08 | 2026-11-07 | Storage: local disk via Django storage API; files served by authenticated endpoints | FINAL (plan) | Plan | DR-07 |
| D-09 | 2026-11-07 | 2D: pdf.js + percent overlay; pypdfium2 server side; annotated export with pypdf + reportlab | FINAL (plan) | Plan | DR-08 |
| D-10 | 2026-11-07 | DXF: ezdxf conversion job | FINAL (plan), revisit after US-037 fidelity test | Plan | DR-09 |
| D-11 | 2026-11-07 | 3D kernel OCP; one mesh per part + face map | PROVISIONAL until spike US-142 | Plan | DR-10 |
| D-12 | 2026-11-07 | 3D viewer: three.js + React Three Fiber + drei | FINAL (plan) | Plan | DR-11 |
| D-13 | 2026-11-07 | AI: provider adapter; configurable across all org-available frontier models; OpenAI text-embedding-3-large (or local); fake provider in tests | FINAL | PO via OQ-04, OQ-07 | DR-12, D-26, D-29 |
| D-14 | 2026-11-07 | Local runtime: Ollama | PROVISIONAL until US-144 | Plan | DR-13 |
| D-15 | 2026-11-07 | Hosting: single Windows PC with Docker WSL2/remote for dev; deploy to Docker if tool is validated | FINAL | PO via OQ-03 | DR-14, D-25 |
| D-16 | 2026-11-07 | Tests: pytest, Vitest/RTL/MSW, Playwright, eval harness | FINAL (plan) | Plan | DR-15 |
| D-17 | 2026-11-07 | Monorepo, uv + npm | FINAL (plan) | Plan | DR-16 |
| D-18 | 2026-11-07 | REST under `/api/`, DRF error shape, observed paths reused | FINAL (plan) | Plan | DR-17 |
| D-19 | 2026-11-07 | AI usage: usage ledger recorded; dummy quota check function implemented, unconstrained for dev | FINAL | PO via OQ-05 | DR-18, D-27 |
| D-20 | 2026-11-07 | Branding: original / internal name (no REA/vendor reuse); assistant handle `@ai`; adapt/reuse review profile texts | FINAL | PO/Legal via OQ-10, OQ-13 | scope §1, D-32, D-35 |
| D-21 | 2026-11-07 | Out of v1: payments, public API, mating checks, text-to-drawing, plugins, WebSockets | FINAL (plan) | Plan | scope §5 |
| D-22 | 2026-11-07 | Autodraft and editor: in scope to try in v1 (via spike US-145); remove if not working well | FINAL | PO via OQ-09 | EPIC-16, D-31 |
| D-23 | 2026-11-07 | User capacity & concurrency: Dev sized for 1–2 users; Prod sized for up to 20 users (concurrency up to ~5 concurrent AI reviews) | FINAL | PO | OQ-01 |
| D-24 | 2026-11-07 | Single sign-on: Local accounts only for dev (SSO not needed now); production auth will use Microsoft Entra ID (OIDC) or organisation SSO | FINAL | PO | OQ-02, US-014 |
| D-25 | 2026-11-07 | Deployment OS & Hosting: Windows PC with remote/WSL2 Docker for services in dev; fully deploy in Docker container environment if tool proves effective | FINAL | PO | OQ-03, US-003, US-131, US-132 |
| D-26 | 2026-11-07 | External frontier AI access: Permitted; configure provider adapter to support all available organisation models via environment settings | FINAL | PO | OQ-04, US-006, US-071, US-103 |
| D-27 | 2026-11-07 | Team AI limits & quotas: Implement a dummy/stub quota check function in the architecture, but leave limits open/unconstrained for dev while recording usage in the ledger | FINAL | PO | OQ-05, US-061, US-062 |
| D-28 | 2026-11-07 | Team structure: Single team scope for now (team-level); keep data model modular to scale to multi-team / organisation-wide later | FINAL | PO | OQ-06, US-020, US-021 |
| D-29 | 2026-11-07 | Reference document retrieval: Use OpenAI `text-embedding-3-large` with pgvector; make embedding provider configurable to allow switching between frontier and local embeddings | FINAL | PO | OQ-07, US-085 |
| D-30 | 2026-11-07 | External / Guest access: No external guests or suppliers (employees only in v1); guest link sharing and public commenting out of scope | FINAL | PO | OQ-08, US-121 |
| D-31 | 2026-11-07 | Autodraft and Drawing Editor: In scope to try in v1 (spike US-145 and initial build); remove if it does not perform or work well | FINAL | PO | OQ-09, EPIC-16, US-145, US-160 |
| D-32 | 2026-11-07 | Review-profile starter texts: Reuse and adapt vendor review profile criteria/texts where needed for internal starter profiles | FINAL | PO / Legal | OQ-10, US-082 |
| D-33 | 2026-11-07 | Allowed emoji reactions: Standard fixed set of 8 curated emojis (👍 👎 ❤️ 🎉 😄 👀 ✅ ❓) | FINAL | PO / Plan | OQ-11, US-057 |
| D-34 | 2026-11-07 | UI languages: English and German supported; provide UI language switcher option with all UI strings externalized in per-feature translation files | FINAL | PO | OQ-12, US-013 |
| D-35 | 2026-11-07 | Product & Assistant naming: Create distinct internal original names (e.g. DFM Reviewer, assistant "Assistant", handle `@ai`); do not reuse REA or vendor names | FINAL | PO | OQ-13, US-012, US-076 |
| D-36 | 2026-11-07 | Trash retention: Keep soft-deleted files indefinitely until permanently deleted in v1 (option a); auto-purging deferred to a future admin scheduled job | FINAL | PO | OQ-14, US-035 |
| D-37 | 2026-11-07 | File size limits: Adopt observed baseline limits (PDF 20 MB, DXF 5 MB, STEP 500 MB, Ref PDF 50 MB, STEP AI review 42.5 MB) as configurable environment settings (`MAX_UPLOAD_MB_PDF`, etc.) | FINAL | PO | OQ-15, US-030, US-031, US-100 |
| D-38 | 2026-11-07 | Review depth: Deep review only in v1 (option a); defer light review until technical capture G3 clarifies differences | FINAL | PO | OQ-16, US-077 |
| D-39 | 2026-11-07 | Pre-release parity & evaluation: Adopt plan recommendation (option a) — verify workflow parity against `parity-checklist.md` and measure AI review quality against internal golden evaluation set (US-140); no live vendor comparisons | FINAL | PO / Plan | OQ-17, US-140, US-141 |
| D-40 | 2026-12-02 | Single seeded default team (`D-28` implementation): Seed one default workspace team (`DEFAULT_TEAM_NAME`, e.g. `"Engineering"`) owned by a seeded `admin` user (`seed_dev`); every first login joins it as `member` with a personal drive instead of creating a team per user. Keep `Team` FKs and `Membership(team, user)` modular so multi-team workspaces can be enabled later. | FINAL | PO | D-28, OQ-06, US-020, US-023 |

When a question in `open-questions.md` is answered, add a row here, mark the question ANSWERED with the D-number, and update the affected stories' status.
