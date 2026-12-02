# Tech stack: decision records

Each record: options, criteria results, choice, why, what would change it. Criteria used everywhere:
**Fit** (to requirements) · **HW** (fit to the single PC: RTX 2000 Ada 16 GB, 64 GB RAM) · **Simple** (a smaller model can build it in small steps) · **Maint** (internal team can maintain) · **Test** (testability) · **Eco** (ecosystem maturity).
Scores: ++ strong, + good, 0 neutral, − weak.

Evidence references: P1/P2/P3 = the three source reports, E = `docs/EMPIRICAL_GAP_REMEDIATION_REPORT.md`, EV = raw files in `evidence/`, RP = `docs/replica-plan.md`.

PROVISIONAL decisions are also listed in `plan/04-open-questions/open-questions.md`.

---

## DR-01 Backend language and framework — **Python 3.12 + Django 5.2 LTS + Django REST Framework**

| Option | Fit | HW | Simple | Maint | Test | Eco |
|---|---|---|---|---|---|---|
| Django + DRF | ++ (auth, sessions, CSRF, ORM, migrations, admin, permissions built in) | ++ | ++ (one obvious way; huge training corpus) | ++ | ++ (pytest-django) | ++ |
| FastAPI + SQLAlchemy + Alembic | + | ++ | + (more pieces to assemble: auth, admin, sessions) | + | ++ | + |
| Node (NestJS) + Prisma | + | ++ | + | + | + | + — but CAD kernel and AI tooling are Python-first |
| .NET | + | + | 0 | + | + | 0 for CAD kernel bindings |

**Why:** the CAD kernel (OCCT bindings), PDF and DXF libraries and AI SDKs are Python-first, so the backend should be Python. Django gives session auth + CSRF (the observed model, P3 §2.1), an operator admin and a fixed project layout, which keeps small-model work predictable. The observed product also runs on Django/DRF (P2 §6, E §1), so its API shapes map onto DRF naturally.
**Would change if:** the organisation mandates a different backend language, or the API must be async-heavy (it isn't: long work runs in jobs).

## DR-02 Frontend — **React 18 + TypeScript + Vite SPA, React Router, TanStack Query, Mantine UI**

| Option | Fit | Simple | Maint | Test | Eco |
|---|---|---|---|---|---|
| React + Vite SPA | ++ (pdf.js and three.js/React Three Fiber are first-class) | ++ | ++ | ++ (Vitest, RTL) | ++ |
| Next.js | + (SSR not needed for an internal SPA) | + (server/client split confuses small models) | + | + | ++ |
| Vue / Svelte | + | + | + | + | + (fewer 3D/PDF React examples) |
| Django templates + htmx | − (3D viewer and drag annotations are client-heavy) | + | + | + | + |

UI kit sub-decision: Mantine (complete components, good docs, MIT) over Chakra (what the vendor uses, which would invite visual copying; see Section 7 of RP) and over shadcn/ui (copy-paste components mean more files per story). **Why:** the viewers are client-heavy, and TanStack Query's `refetchInterval` covers the polling model directly (P1 §3.10, P3 §1.1).
**Would change if:** the organisation has an internal design system that requires another framework.

## DR-03 Database — **PostgreSQL 16**

Options: PostgreSQL · SQLite · SQL Server. PostgreSQL: ++ JSONB for review results, model info and document JSON; ++ full-text search for the file list; `pgvector` available if reference retrieval needs it (DR-12); ++ Django support; runs in Docker on the PC. SQLite: simpler, but weak with concurrent job writers and has no pgvector. SQL Server: possible in the organisation, but weaker Django and JSON support.
**Why:** JSON-heavy entities (observed `results`, `model-info`, `document`; P3 §2.3, §2.6, §2.8) plus concurrent workers.
**Would change if:** IT requires a managed SQL Server. Cost then is moderate: the ORM hides most of it, except JSONB queries.

## DR-04 Background jobs — **Celery 5 + Redis** (PROVISIONAL, tied to hosting OQ-03)

| Option | Fit | HW/OS | Simple | Eco |
|---|---|---|---|---|
| Celery + Redis | ++ (retries, time limits, separate queues for GPU vs CPU work) | + (Windows: only `--pool=solo` or threads; fine in Docker/Linux) | + (well known to models) | ++ |
| Django 5.2 + `django-tasks` DB backend | + | ++ (no Redis) | ++ | 0 (young) |
| Dramatiq + Redis | + | + | + | + |
| Postgres-backed queue (Procrastinate) | + | ++ | + | 0 |

**Why:** the jobs (DXF→PDF, STEP→GLB, AI review, Assistant reply) need time limits, retries and per-queue concurrency (one GPU queue). Celery is the most documented choice. Every job goes through one wrapper (US-013), so swapping the runner later touches one module.
**Would change if:** hosting must be native Windows without Docker. Then use `django-tasks` or Procrastinate; cost is low thanks to the wrapper.

## DR-05 Real-time updates — **HTTP polling, no WebSockets**

Options: polling · Server-Sent Events · WebSockets (Django Channels). The observed product polls everywhere: review status about every 2 s, conversions about every 3 s, document state with `since=` (P1 §3.10, P3 §1.1–1.2, §2.7). Polling is ++ simple and testable, and good enough for internal user counts.
**Would change if:** multi-user live editing (EPIC-16) is in scope and polling latency is measured as too high.

## DR-06 Authentication — **Django session + CSRF; local accounts for development; organisation SSO via OIDC** (SSO provider PROVISIONAL, OQ-02)

Options: session + OIDC (`mozilla-django-oidc`) · django-allauth (OIDC + SAML + local) · JWT tokens · Windows-integrated auth (Kerberos via reverse proxy).
**Why:** session + CSRF is observed (P3 §2.1) and is the simplest secure choice for a same-origin SPA. Local accounts let development and tests run without the identity provider. OIDC is the common org SSO protocol; the most likely provider is Microsoft Entra ID (ASSUMED).
**Would change if:** IT requires SAML only (switch to allauth; moderate cost, US-022 only), or Kerberos (reverse-proxy header auth; moderate cost).

## DR-07 File storage — **Django storage API on local disk; S3-compatible (MinIO) as an option**

Options: local filesystem · MinIO/S3 with presigned URLs · database blobs.
**Why:** one PC; Django's `FileField` storage abstraction lets the backend change by configuration. The observed presigned direct upload (P2 §2.2) is out of v1: files up to 500 MB stream fine through Django on a LAN. Files are served via an authenticated download endpoint, never as public URLs.
**Would change if:** multi-server hosting, or uploads over a slow WAN.

## DR-08 2D drawing rendering and annotation — **pdf.js in the browser; percent-coordinate DOM/SVG overlay; pypdfium2 on the server**

Options for the client: pdf.js canvas · server-rendered PNG tiles. Options for the server: pypdfium2 (Apache/BSD) · PyMuPDF (AGPL, a licence concern) · pdf2image/poppler (GPL tooling).
**Why:** pins are stored as `x_percent`/`y_percent` 0–100 per page, which is observed in three files (P1 §2.9, P2 §4.1, P3 §2.3, EV query cache). The overlay then needs no transform maths. pypdfium2 handles page count and page rasterisation for the AI input, with a permissive licence. The annotated PDF export uses `pypdf` + `reportlab` (both BSD).
**Would change if:** the evaluation shows that vector text extraction is needed for localisation (spike US-141). pypdfium2 can also extract text.

## DR-09 DXF support — **ezdxf (MIT) render to PDF in a background job**

Options: ezdxf drawing add-on · LibreCAD/ODA converter CLI · reject DXF. Observed behaviour: DXF is converted to PDF asynchronously (`pdf_status`, P1 §2.2; EV drawing detail fields `dxf_file`, `pdf_status`, `pdf_error`).
**Why:** pure Python and pip-installable. Fidelity on complex DXF files is a risk; it is tested with real files in US-037.
**Would change if:** fidelity is poor on organisation DXFs. Then use the ODA File Converter (free, licence check needed).

## DR-10 CAD kernel and 3D pipeline — **OCCT through `cadquery-ocp` (OCP) wheels; GLB written with `trimesh`/`pygltflib`; one mesh per part plus a triangle→face map** (face packaging PROVISIONAL until spike US-142)

Kernel options: OCP (pip wheels, Windows + Linux) · pythonocc-core (conda only) · commercial kernels. The observed product uses OCCT 7.9 (`"Open CASCADE STEP translator 7.9 1"`, P3 §2.6).
Face-identity options:
| Option | Evidence | Perf | Simple |
|---|---|---|---|
| A. One mesh per B-Rep face, named `face-N` | E §2.3 claims this for the Autodraft faces preview (no raw evidence file) | − on parts with thousands of faces (one draw call per face) | ++ |
| B. One mesh per part + `faceRanges`/triangle→face array in a sidecar JSON | none (design) | ++ | + (raycast gives `faceIndex` → look up face id; highlight by drawing a subset) |
| C. Custom `_FACE_ID` vertex attribute + shader | P1 §6 (design, contradicted by P2 §8.3) | ++ | − (custom shaders, Draco quantisation pitfalls) |

**Choice:** B as the default, keeping the `face-N` naming as the public face ID string so it matches the observed convention (P2 §5, P3 §2.8 datum `index`). **Why:** it is as fast as C without custom GLSL, and it is easy to test (pure data). Spike US-142 measures A against B on a large part.
**Would change if:** the spike shows B's highlight or picking is too complex, or the vendor's main viewer GLB (capture G7) shows a better pattern.

## DR-11 3D viewer — **three.js + @react-three/fiber + @react-three/drei**

Options: R3F · plain three.js · Babylon.js · a commercial CAD viewer SDK. Observed vendor stack: three.js + R3F (P1 §3.1, P2 §1). R3F fits React state management; drei gives OrbitControls, a view cube (`GizmoViewcube`) and `Html` pins.
**Would change if:** performance on large assemblies fails. Fall back to plain three.js in the viewer component only.

## DR-12 AI access — **one provider-neutral adapter; frontier API by default; local Ollama for embeddings and optional local LLM** (details in `hardware-and-models.md`; provider PROVISIONAL, OQ-04)

Options: frontier API only · local only · hybrid. **Why:** reading dense engineering drawings is vision-heavy, and models that fit in 16 GB are much weaker at it (to be confirmed by US-144). Embeddings and simple drafting fit locally. One `AIProvider` interface with `fake`, `frontier` and `local` implementations lets every story test without network access (`LLM_PROVIDER=fake`).
**Would change if:** the organisation forbids sending drawings to external APIs (then local-only, with quality reduced; see `hardware-and-models.md` fallback).

## DR-13 Local model runtime — **Ollama** (PROVISIONAL)

Options: Ollama · llama.cpp server · vLLM (Linux/WSL only) · LM Studio. Ollama: ++ Windows-native, OpenAI-compatible endpoint, one-command model pulls, GPU support for Ada cards. vLLM gives the best throughput, but is Linux-only and harder to run. **Would change if:** concurrency needs exceed what Ollama serves (measure in US-144).

## DR-14 Hosting — **single PC: app processes native for development; PostgreSQL + Redis in Docker; production-like run = Docker Compose** (PROVISIONAL, OQ-03)

Options: Docker Compose on the PC (Linux containers via WSL2) · native Windows services · organisation server or VM · organisation cloud. Docker Compose keeps environments identical and supports GPU passthrough for Ollama if needed.
**Would change if:** IT provides a server, or Docker Desktop is not allowed. Cost: low for app code, moderate for operations docs.

## DR-15 Test tooling

| Level | Tool |
|---|---|
| Backend unit + API | pytest, pytest-django, factory_boy, DRF `APIClient` |
| Frontend unit + component | Vitest, React Testing Library, MSW (mock HTTP in component tests) |
| End-to-end | Playwright against the running stack with `LLM_PROVIDER=fake` |
| CAD and PDF pipelines | pytest with small fixture files in `backend/tests/fixtures/` |
| AI quality | the evaluation harness (`eval/`, US-140): scored runs on a labelled set; never in CI with real keys |
| Lint / types | ruff (lint + format); ESLint + Prettier + `tsc --noEmit` |

Options considered: Jest (slower with Vite; Vitest is native), Cypress (Playwright has better multi-tab support and a faster runner). **Would change if:** the organisation's CI standard dictates other tools.

## DR-16 Package and repo management — **monorepo; `uv` for Python, `npm` for the frontend**

Options: uv · poetry · pip + venv; npm · pnpm. uv is fast, gives one lockfile and runs as `uv run <cmd>`, which suits the commands an agent types. npm needs no extra install. **Would change if:** an organisation proxy blocks uv (fall back to pip + venv; low cost).

## DR-17 API style — **REST under `/api/`, trailing slashes, DRF conventions; errors as `{"detail": "..."}` with optional `"code"`**

Observed: the web app uses `/api/...` with session auth (E §1, EV perf entries), and 404s return `{"detail": "No ReviewFile matches the given query."}` (EV `authenticated_draft_detail.json`). DRF produces this shape by default. Resource names follow the observed paths where we have them (e.g. `/api/comments/{id}/resolve/`), so the parity checklist stays meaningful. A separate public `/api/v1/` with API keys is out of v1 (scope doc).

## DR-18 Billing — **no payment integration; an internal usage ledger with optional team quotas** (quota policy PROVISIONAL, OQ-05)

Options: replicate credits + Stripe · usage ledger + quotas · no metering. For an internal tool, payments are out of scope. The ledger shape is observed (P3 §3, EV `/api/team/ai-usage/`) and is kept so that AI cost per team is visible.
