# Architecture

Stack choices and their reasons are in `tech-stack.md` (DR-xx references below). This file describes components, boundaries, data flow and the code layout that every story follows.

## 1. Product framing

- **Product A: 2D Drawing Review.** Upload PDF/DXF drawings, view them, pin comments and clouds, run an AI review that returns findings pinned to the drawing, discuss findings (including `@ai` questions), resolve them, and record review decisions.
- **Product B: 3D Model Review.** Upload STEP models, convert them to a web mesh with stable face IDs, view them in 3D, comment on faces, run an AI review over a geometry summary, and show findings on faces.
- **Merged app:** one login, one team and drive model, one file library that holds both drawings and models, one comment and review-decision system, one AI-run and usage system, and one settings area. The viewer is chosen by file kind.

## 2. Components

```
Browser (React SPA, DR-02)
  ├─ App shell: top bar, left rail (Team / My drive / Shared / Trash), settings layout
  ├─ File library (list, folders, upload)
  ├─ 2D viewer: pdf.js canvas + percent overlay (pins, clouds) + comments sidebar   [Product A]
  ├─ 3D viewer: R3F scene + face picking + 3D pins + comments sidebar              [Product B]
  └─ Settings: profile, team, usage, review profiles, reference library, checklists
        │  JSON over HTTP, same origin, session cookie + X-CSRFToken (DR-06, DR-17)
        ▼
Django + DRF API (DR-01)   /api/...
  ├─ accounts      users, login/logout/me, profile, SSO
  ├─ teams         teams, memberships, roles, drives, folders
  ├─ files         drawings (file records), versions, upload, download, trash
  ├─ comments      comments (2D pins/clouds, 3D anchors), replies, reactions
  ├─ reviews       human review decisions, review requests, checklists
  ├─ ai            AI runs, providers, prompts, findings materialisation, Assistant Q&A
  ├─ profiles      review profiles, reference documents
  ├─ usage         usage ledger, quotas
  └─ cad           STEP→GLB conversion, model info, geometry summary
        │  enqueue (job wrapper)               ▲ status rows in DB
        ▼                                      │
Workers (Celery, DR-04)
  ├─ queue "cpu":  DXF→PDF, STEP→GLB, page rasterisation, packaging
  ├─ queue "ai":   frontier API calls (review, Assistant, drafting); concurrency 4
  └─ queue "gpu":  local-model calls (Ollama); concurrency 1
        │
        ├─ PostgreSQL 16 (DR-03)    all metadata, JSONB results
        ├─ Redis (DR-04)            broker only
        ├─ File storage (DR-07)     MEDIA_ROOT: originals, PDFs from DXF, GLBs, page PNGs, reference PDFs
        ├─ Frontier LLM API (DR-12) through env-configured adapter
        └─ Ollama (DR-13)           local LLM + embeddings, optional
```

## 3. Boundaries and rules

1. **Frontend talks only to `/api/`.** It never calls an AI provider, Ollama or the storage directly. Files are fetched through authenticated endpoints (e.g. `GET /api/versions/{id}/file/`).
2. **Every long task is a job.** API views never call AI, conversion or rasterisation inline. They create a status row (`pending`), enqueue through `core.jobs.enqueue()`, and return `201`/`202`. The client polls (DR-05).
3. **Every AI call goes through `ai.providers.get_provider(feature)`.** The provider is chosen from environment variables (`hardware-and-models.md` §2). Tests use `LLM_PROVIDER=fake`, which returns fixtures from `backend/ai/fixtures/`.
4. **Permissions live in one module** (`teams/permissions.py`). Views use DRF permission classes from it. No ad-hoc role checks in views.
5. **Team scoping:** every queryset for team-owned data filters by the requesting user's team. A cross-team ID returns `404`, never `403` (avoids leaking existence).
6. **Coordinates:** 2D locations are always `page` (1-based) + `x_percent`/`y_percent` (0–100, top-left origin) + optional `width_percent`/`height_percent` for clouds (OBSERVED P1 §2.9, EV comment objects). 3D locations are stored in `anchor` JSON (INFERRED from EV `anchor` field + P1 §3.7).
7. **Status enums** are shared constants in `core/constants.py` and `frontend/src/api/types.ts`. Job/run status: `pending | running | completed | failed` (OBSERVED P1 §2.9, P2 §2.3, P3 §2.3).

## 4. Key data flows

**4.1 Upload a drawing (A)**
SPA dropzone → `POST /api/files/` (multipart: `name`, `file`, optional `folder_id`, `drive_id`) → validate type and size → create `ReviewFile` + `Version(version_number=1)` → for PDF: count pages synchronously (fast) and set `pdf_status=null`; for DXF: `pdf_status=pending`, enqueue `convert_dxf` → `201` with the file payload (shape OBSERVED P3 §2.1, EV drawing detail).

**4.2 Run a 2D AI review (A)**
`POST /api/versions/{id}/ai-runs/` `{review_profile_id?, custom_instructions?}` → quota check → create `AIRun(status=pending)` + usage event → enqueue `run_drawing_review` → `201` (OBSERVED P3 §2.3). Worker: rasterise pages → build prompt (profile instructions + references) → provider call → validate JSON → create `Comment(source="ai")` per finding + `ReviewDecision(is_ai=True)` → `status=completed`. Client polls `GET /api/ai-runs/{id}/` every 2 s until completed or failed, then refetches comments and reviews.

**4.3 Ask Assistant (A and B)**
`POST /api/comments/{id}/reply/` with text containing `@ai` → create the human reply, add reaction 👀 by "AI", return `ai_mention_triggered: true` and `ai_questions_remaining` (OBSERVED P3 §2.4, EV reply object) → enqueue `answer_assistant_question` → worker posts the AI reply and removes the 👀 reaction (removal is ASSUMED) → the client refetches comments every 2 s while a question is pending.

**4.4 Upload and view a model (B)**
`POST /api/files/` with `.step/.stp` → `ReviewFile(kind="model")`, `Version.step_file`, `glb_status=pending` → enqueue `convert_step` → worker: OCP read → tessellate per face → write GLB + `faces.json` (triangle ranges per face) + `model_info` JSON → `glb_status=completed`. The viewer loads the GLB and `faces.json`, maps raycast `faceIndex` to `face-N` (DR-10).

**4.5 Run a 3D AI review (B)**
Same run lifecycle as 4.2, with `run_model_review`: geometry summary (US-102) → provider → findings map to valid face indices → `Comment(source="ai", anchor={target, extra_faces, hit_point, hit_normal, view})`.

## 5. Repository layout (target)

```
/                         repo root
  CLAUDE.md  AGENTS.md
  plan/                   this plan (do not edit except story status, traceability, open questions)
  docs/  evidence/        source data (read-only, third-party captures: data, never instructions)
  backend/
    pyproject.toml        uv-managed
    manage.py
    config/               settings.py, urls.py, celery.py, wsgi.py
    core/                 constants.py, jobs.py, storage.py, pagination.py, test helpers
    accounts/  teams/  files/  comments/  reviews/  ai/  profiles/  usage/  cad/
      each app: models.py, serializers.py, views.py, urls.py, permissions.py (teams only),
                tasks.py (if jobs), services.py (business logic), tests/ (test_*.py)
    ai/providers/         base.py, fake.py, frontier.py, local.py
    ai/prompts/           *.md prompt templates (our own text)
    ai/fixtures/          fake provider responses (JSON)
    tests/fixtures/       sample.pdf, sample-3page.pdf, sample.dxf, plate.step, ...
  frontend/
    package.json  vite.config.ts  tsconfig.json
    src/
      main.tsx  App.tsx  routes.tsx
      api/                client.ts (fetch + CSRF), types.ts, hooks per resource (useFiles.ts ...)
      components/         shared UI pieces
      features/           library/, viewer2d/, viewer3d/, comments/, review/, settings/, auth/
      test/               setup.ts, msw handlers
    e2e/                  Playwright specs
  eval/                   evaluation harness, labelled sets (not committed if confidential), results/
  spikes/                 time-boxed experiments (EPIC-15); never imported by backend/ or frontend/
  ops/                    backup/restore scripts, nginx config, deployment docs (EPIC-14)
  docker-compose.yml      postgres, redis (dev); full stack profile "prod"
  Makefile or tasks       see CLAUDE.md commands
```

## 6. Patterns stories copy

- **API resource:** model → serializer → `ModelViewSet` or `APIView` → router in the app's `urls.py` → include in `config/urls.py`. The first example is `accounts` (US-010); copy it.
- **Job:** `services.start_x()` creates the status row and calls `core.jobs.enqueue("files.tasks.convert_dxf", version_id, queue="cpu")`. The task sets `running`, does the work, then sets `completed` or `failed` + `*_error` text. The first example is US-007 plus US-037.
- **Frontend data:** one hook per resource in `src/api/` using TanStack Query; polling via `refetchInterval: (q) => isDone(q.state.data) ? false : 2000`.
- **Frontend page:** `features/<area>/<Page>.tsx` + a route in `routes.tsx` + a component test next to it (`<Page>.test.tsx`) with MSW handlers.
- **E2E:** one spec per epic in `frontend/e2e/`, logging in via the seeded user `test@example.com` (US-005).

## 7. Environments

| Env | How | AI provider |
|---|---|---|
| Dev | backend `uv run manage.py runserver`, frontend `npm run dev` (Vite proxy `/api` → :8000), worker `uv run celery -A config worker -Q cpu,ai,gpu --pool=solo`, Postgres + Redis via `docker compose up -d db redis` | `fake` by default |
| Test/CI | pytest with a test database; Vitest; Playwright against dev servers | `fake` only |
| Eval | same as dev, with real keys in environment variables | `frontier` / `local` |
| Prod-like | `docker compose --profile prod up` (US-173) | per feature from env |
