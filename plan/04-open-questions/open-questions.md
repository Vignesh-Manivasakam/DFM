# Open questions

Each question has options, a recommendation (the provisional default the plan uses), impact, the stories it affects, and the cost of changing it later. **You (the product owner) decide.** Record answers in `decisions-log.md`.

Agents: add new questions at the bottom using the same format, with the next free number. Never delete a question; mark it `ANSWERED → see decisions-log D-xx`.

Priority: **P0** = answer before the build starts, **P1** = before the affected epic, **P2** = later.

---

### OQ-01 How many users, and how many at once? (P1) — ANSWERED → see decisions-log D-23
- **Decision:** Dev: 1–2 users; Prod: up to 20 users (concurrency ~5 AI reviews running at the same time).
- **Options:** (a) up to 20 users, a few at once; (b) 20–200 users; (c) more than 200, or several sites.
- **Recommendation (provisional):** (a)/(b), with no more than 5 AI reviews running at the same time.
- **Impact:** worker concurrency, whether one PC is enough, the GPU queue, and AI cost.
- **Stories:** US-007, US-132, US-134, US-144.
- **Cost to change later:** low for (b); high for (c), which needs a server and possibly S3 storage (DR-07).

### OQ-02 Which single sign-on does IT provide? (P0) — ANSWERED → see decisions-log D-24
- **Decision:** Local accounts only for dev now (SSO not needed for dev). For production / later, use Microsoft Entra ID (OIDC) or organisation SSO.
- **Options:** (a) OIDC, e.g. Microsoft Entra ID; (b) SAML; (c) Windows-integrated (Kerberos) through a reverse proxy; (d) local accounts only.
- **Recommendation (provisional):** (a) OIDC, with local accounts kept for development and tests.
- **Impact:** login flow and user provisioning.
- **Stories:** US-014 (READY via D-24); US-010/US-011 are unaffected.
- **Cost to change later:** moderate, contained in US-014.

### OQ-03 Where and on what OS will it run? (P0) — ANSWERED → see decisions-log D-25
- **Decision:** Windows PC for development with remote/WSL2 Docker for Postgres/Redis services; deploy in full Docker container environment if tool is validated.
- **Options:** (a) the single Windows PC, with Docker Desktop (WSL2) for Postgres/Redis and a Compose production profile; (b) the PC, native Windows services with no Docker; (c) an organisation Linux server or VM; (d) organisation cloud.
- **Recommendation (provisional):** (a).
- **Impact:** DR-04 (Celery needs `--pool=solo` on native Windows; without Docker, Redis has to be replaced), DR-14, backups, how others reach the app (PC hostname, firewall, HTTPS certificate).
- **Stories:** US-003, US-007, US-131, US-132.
- **Cost to change later:** low to moderate, because all jobs go through `core/jobs.py`.

### OQ-04 May drawings and model summaries be sent to an external frontier AI API, and which provider/endpoint? (P0) — ANSWERED → see decisions-log D-26
- **Decision:** Yes, permitted via organisation access; make model access configurable to support all available organisation models via the provider adapter.
- **Options:** (a) yes, through an organisation-approved tenant with zero data retention; (b) only geometry summaries and text, no drawing images; (c) no, local models only.
- **Recommendation (provisional):** (a). The adapter supports any OpenAI-compatible or Anthropic endpoint through environment variables.
- **Impact:** 2D review quality depends heavily on this (`hardware-and-models.md`). With (c), expect much weaker reviews.
- **Stories:** US-006, US-071, US-076, US-083, US-103, US-141, US-144.
- **Cost to change later:** low in code (configuration), high in quality.

### OQ-05 Should AI use be limited per team? (P1) — ANSWERED → see decisions-log D-27
- **Decision:** Implement a dummy/stub quota check function in the architecture, but leave limits open/unconstrained for dev while recording usage in the ledger.
- **Options:** (a) no limits, record usage only; (b) monthly credit quota per team, blocking when used up; (c) quota with a warning only.
- **Recommendation (provisional):** (a). The ledger (US-061) is built either way.
- **Impact:** quota checks in run creation.
- **Stories:** US-062 (READY via D-27).
- **Cost to change later:** low.

### OQ-06 One team for the whole organisation, or many teams? (P1) — ANSWERED → see decisions-log D-28, D-40
- **Decision:** Single team scope for now (department/team level); design data model cleanly so it can scale to multiple teams / organisation-wide later.
- **Options:** (a) one team per user, with many teams in the system (department-level); (b) one organisation-wide team; (c) users in several teams.
- **Recommendation (provisional):** (a), matching the observed model (one `team` object per user, EV).
- **Impact:** data model constraints, team switching UI.
- **Stories:** US-020, US-021, US-023.
- **Cost to change later:** (c) is expensive (every query is team-scoped).

### OQ-07 How should reference documents be used in reviews? (P2) — ANSWERED → see decisions-log D-29
- **Decision:** Use OpenAI `text-embedding-3-large` with pgvector retrieval; keep embedding adapter configurable for frontier or local models.
- **Options:** (a) local embeddings + pgvector retrieval of relevant pages; (b) send whole reference PDFs to the frontier model; (c) no reference use in v1.
- **Recommendation (provisional):** (a). Also blocked by data: how the vendor shows citations (`reference_citation` shape unknown).
- **Stories:** US-085.
- **Cost to change later:** low.

### OQ-08 Will people outside the organisation (suppliers, guests) use the app? (P1) — ANSWERED → see decisions-log D-30
- **Decision:** No (internal employees only in v1). No external guest links or guest commenting.
- **Options:** (a) no, employees only; (b) view-only guest links; (c) guest commenting.
- **Recommendation (provisional):** (a).
- **Impact:** link sharing, guest view, auth model, security review.
- **Stories:** US-121 (CANCELLED via D-30), US-120.
- **Cost to change later:** moderate.

### OQ-09 Are Autodraft (STEP → 2D drawing) and the drawing editor in scope? (P1) — ANSWERED → see decisions-log D-31
- **Decision:** Try in v1 (via spike US-145 and implementation); if it does not work well, remove or deprecate it.
- **Options:** (a) out of v1; (b) spike first (US-145), decide on its results; (c) in v1.
- **Recommendation (provisional):** (b). EPIC-16 stays DECISION-NEEDED until then.
- **Impact:** 4–10 extra stories; the most complex, least evidenced feature.
- **Stories:** US-145 (READY via D-31), US-160–US-163 (READY via D-31).
- **Cost to change later:** none for deferring.

### OQ-10 May the vendor's built-in review-profile texts be reused? (P1, legal) — ANSWERED → see decisions-log D-32
- **Decision:** Reuse and adapt vendor review profile criteria/texts where needed for internal starter profiles.
- **Options:** (a) write our own starter profiles; (b) adapt vendor texts; (c) reuse verbatim.
- **Recommendation (provisional):** (a) until a legal decision is made.
- **Stories:** US-082 (READY via D-32).
- **Cost to change later:** low (seed data only).

### OQ-11 Which emoji reactions are allowed? (P2) — ANSWERED → see decisions-log D-33
- **Decision:** Fixed standard set of 8 curated emojis: 👍 👎 ❤️ 🎉 😄 👀 ✅ ❓.
- **Options:** (a) a fixed set of 8: 👍 👎 ❤️ 🎉 😄 👀 ✅ ❓; (b) any emoji.
- **Recommendation (provisional):** (a). The count of 8 comes from E §4.2 without raw evidence; the set itself is our choice.
- **Stories:** US-057.
- **Cost to change later:** trivial.

### OQ-12 UI languages? (P2) — ANSWERED → see decisions-log D-34
- **Decision:** English and German; provide language switcher option in the UI with strings externalized per feature in translation files.
- **Options:** (a) English only; (b) English + German; (c) more.
- **Recommendation (provisional):** (a), but all UI strings live in one file per feature so translation can be added later. A user `language` field exists (O).
- **Stories:** US-013, all UI stories.
- **Cost to change later:** moderate if strings are scattered; low with the rule above.

### OQ-13 Product name, assistant name and mention handle? (P1, branding) — ANSWERED → see decisions-log D-35
- **Decision:** Original internal names (e.g. DFM Reviewer, assistant "Assistant", handle `@ai`); do not reuse REA or vendor names.
- **Options:** (a) neutral internal names, e.g. assistant "Assistant" with handle `@ai`; (b) a company product name; (c) copy vendor names (not recommended).
- **Recommendation (provisional):** (a). The handle is a setting `ASSISTANT_HANDLE` (default `ai`), so `@ai` triggers it.
- **Stories:** US-012, US-076.
- **Cost to change later:** trivial.

### OQ-14 Retention for trashed files? (P2) — ANSWERED → see decisions-log D-36
- **Decision:** Option (a) in v1 — keep soft-deleted files until permanently deleted; auto-purge deferred to a later admin job.
- **Options:** (a) keep until permanently deleted; (b) auto-purge after 30 days (I: P1 §2.5 mentions 30-day deletion).
- **Recommendation (provisional):** (a) in v1. Purge is a later admin job.
- **Stories:** US-035.
- **Cost to change later:** low.

### OQ-15 File size limits? (P1) — ANSWERED → see decisions-log D-37
- **Decision:** Option (a) — baseline observed limits (PDF 20 MB, DXF 5 MB, STEP 500 MB, Ref PDF 50 MB, STEP AI review 42.5 MB) as configurable environment settings (`MAX_UPLOAD_MB_PDF`, etc.).
- **Options:** (a) the observed limits: PDF 20 MB, DXF 5 MB, STEP 500 MB, reference PDF 50 MB, STEP AI review 42.5 MB (P1 §2.3; E; screen text); (b) organisation-specific limits.
- **Recommendation (provisional):** (a), all as settings (`MAX_UPLOAD_MB_PDF` etc.).
- **Stories:** US-030, US-031, US-037, US-084, US-100, US-103.
- **Cost to change later:** trivial.

### OQ-16 Is the "light" review depth needed? (P2) — ANSWERED → see decisions-log D-38
- **Decision:** Option (a) — deep review only in v1 until capture G3 shows how light review differs.
- **Options:** (a) deep only; (b) light + deep.
- **Recommendation (provisional):** (a) until capture G3 shows how light differs.
- **Stories:** US-077 (BLOCKED-BY-DATA).
- **Cost to change later:** low.

### OQ-17 Should anything be measured against the live products before release? (P2) — ANSWERED → see decisions-log D-39
- **Decision:** Adopt plan recommendation (option a) — verify workflow parity against `parity-checklist.md` and measure AI review quality against internal golden evaluation set (US-140); no live vendor comparisons.
- **Options:** (a) workflow parity only (`parity-checklist.md`); (b) also compare AI findings on the same test drawings.
- **Recommendation (provisional):** (a), plus our own evaluation set (US-140). Comparing AI output needs vendor credits and raises terms-of-service questions.
- **Stories:** US-140, US-141.
- **Cost to change later:** none.

### OQ-18 Should the generation editor's SPA route `/drawings/<id>/edit` become `/files/<id>/edit`?
- **Question:** Since generated drafts are listed in the `/files` library (with `type: "draft"`) and review viewers use `/files/:id`, should the EPIC-16 editor route `/drawings/<id>/edit` become `/files/<id>/edit`?
- **Options:** (a) rename the SPA route to `/files/<id>/edit` while keeping backend `/api/drawing-documents/` as is; (b) keep both `/drawings/<id>/edit` and `/api/drawing-documents/` separate from `/files`.
- **Recommendation (suggested):** (a) — yes for the SPA route (`/files/<id>/edit`) so library and viewer/editor URLs match; keep `/api/drawing-documents/` as is.
- **Stories:** EPIC-16 (`US-162`, `US-161`, `US-163`), `plan/01-architecture/api-catalogue.md`.
- **Cost to change later:** low (if settled before implementing EPIC-16).

### OQ-19 ZIP bulk upload behaviour (`US-039`, `G4`)
- **Question:** How should bulk ZIP uploads behave for folder structure, container creation, partial failures, and total archive size limits?
- **Decisions needed from PO:**
  1. *Flat vs. tree:* Should directories inside a `.zip` recreate nested `Folder` records in the target drive, or flatten all valid entries into the current folder?
  2. *Container vs. discrete files:* Should a mixed `.zip` (e.g. 1 STEP + N PDFs) import as discrete `ReviewFile` records, or automatically create a Release Package (`US-122`)?
  3. *Duplicates & partial failure:* When a filename already exists or one entry inside the `.zip` is unsupported/oversize, should we upload as a new revision (`v+1`), skip with a per-entry error summary, or reject the whole archive? What total archive size limit (`MAX_UPLOAD_MB_ZIP`)?
- **Stories:** `US-039`.
- **Cost to change later:** medium (affects API response shape and folder import logic).

### OQ-20 Email notification triggers and transport (`US-094`, `G13`)
- **Question:** Which events should trigger email notifications, who should receive them, and what SMTP transport will be used in production?
- **Decisions needed from PO:**
  1. *Triggers:* Which events send email — (a) human review decision only, (b) completed AI review run, (c) assigned `ReviewRequest` (`US-091`), and/or (d) `@ai`/teammate reply mention?
  2. *Recipients:* Only `file.created_by`, all thread participants, or explicitly requested reviewers?
  3. *Mail transport:* Which internal SMTP host (`EMAIL_HOST`, `DEFAULT_FROM_EMAIL`) is available for Docker production deployment?
- **Stories:** `US-094`.
- **Cost to change later:** low (notifications sit behind a service hook).

### OQ-21 Revision comparison scope and UX (`US-124`)
- **Question:** What visual comparison modes and file kinds should revision compare support in the first version?
- **Decisions needed from PO:**
  1. *2D compare UX:* Side-by-side synchronized pan/zoom between v1 and v2, pixel red/green overlay diff, or both?
  2. *Scope (`2D` vs `3D`):* Should v1 cover **2D PDF visual diff only**, or also include 3D STEP geometry/mesh overlay diff?
  3. *Metadata/comment diff:* Should compare include a side-by-side list diff of comments resolved vs carried forward (`US-058`) and review status changes?
- **Stories:** `US-124`.
- **Cost to change later:** high for 3D diff; medium for 2D visual diff.

### OQ-22 Login rate-limit scope and HTTPS cookie flag for production (`US-010`)
- **Question:** For production deployment, should failed-login throttling remain strictly per-email (10 failures per 15 minutes, reset on success) or also throttle by client IP, and should `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` be driven by an environment variable when served over HTTPS?
- **Assumptions made in US-010:**
  1. Per-email cache counter (case-insensitive SHA-256 key, 10 allowed failures, 11th returns 429 within 15 minutes, cleared on successful login).
  2. `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`, `CSRF_COOKIE_SAMESITE = "Lax"`, leaving `*_SECURE` at Django defaults (`False`) so HTTP local dev and test clients work without HTTPS.
  3. CSRF is explicitly enforced on `POST /api/auth/login/` as well as `POST /api/auth/logout/`, and `MeSerializer` exposes the 13 `User` fields from `data-model.md` plus `team`/`role` (`null` until US-020).
- **Options:** (a) Keep per-email throttling and make `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` configurable via env for HTTPS deployment; (b) also add DRF `AnonRateThrottle` / IP rate limiting on login.
- **Recommendation (provisional):** (a) — simple per-email cache counter for internal team size (OQ-01: ~20 users) plus env-driven `*_SECURE` flags in production deployment (EPIC-13).
- **Stories:** `US-010`, `US-131`.
- **Cost to change later:** low (isolated in `accounts/services.py` and `config/settings.py`).
- **Deployment notes for the ops story (`US-131` / EPIC-13):**
  - (a) The login throttle counts per email only, so an attacker can lock a target account for 15 minutes; consider adding per-IP counting.
  - (b) There is no `CACHES` setting, so Django's per-process local-memory cache (`LocMemCache`) is in use: with `N` server processes the throttle allows about `10×N` failures, and a successful login clears only one process's counter; configure a shared cache (Redis) before multi-process deployment.
  - (c) `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE` must be `True` behind HTTPS.

### OQ-23 Production bootstrap for the first default-team admin (`US-020`, `D-40`, `US-131`)
- **Question:** Under `D-40`, ordinary users who log in via `ensure_user_workspace()` always join as `member`, and only `seed_dev` creates an `admin` `Membership` via `ensure_default_team(admin_user=...)`. How should the first team `admin` be provisioned in production where `seed_dev` is disabled (`DEBUG=false`)?
- **US-020 text alignment:** US-020 lines 30, 41 (AC 3), and 54 (`TC-020-03`) were corrected to match `D-40` (ordinary logins always receive `role="member"`; only the seeded admin receives `role="admin"`).
- **Assumptions made in US-020 (implementing `D-40`):**
  1. `ensure_user_workspace(user, default_role="member")` always joins unassigned users as `member` (never auto-promoting an ordinary login user to `admin`). Admin membership is created via `ensure_default_team(admin_user=...)` in `seed_dev`.
  2. `GET /api/drives/` returns a plain JSON list of `{id, kind, name, role, member_count, external, externals}` where team drive `role` is `"owner"` for `admin` and `"editor"` for `member`/`billing_admin` (per US-020 `[ASSUMED]`), and personal drive `role` is `"owner"`.
- **Options:** (a) Add a dedicated production-safe management command (e.g. `ensure_team_admin` / `bootstrap_team`) or `DEFAULT_ADMIN_EMAIL` setting checked during user provisioning; (b) promote an existing user via Django admin or `US-130` internal staff tools.
- **Recommendation:** (a) — add an explicit production bootstrap command or `DEFAULT_ADMIN_EMAIL` setting in `US-131`.
- **Impact:** Production deployment onboarding when `DEBUG=false`.
- **Stories:** `US-020`, `US-014`, `US-130`, `US-131`.
- **Cost to change later:** low (isolated in `teams/services.py` and an ops management command).
- **Deployment notes for the ops story (`US-131`):**
  - There is no production bootstrap for the first team admin: `seed_dev` is development-only (`CommandError("seed_dev only runs with DEBUG=true")` when `DEBUG=False`).
  - Django's `createsuperuser` only creates a `User` (`is_staff=True`, `is_superuser=True`) and does **not** create a `Membership` or `Drive`.
  - `US-131` needs a dedicated management command or setting (such as `DEFAULT_ADMIN_EMAIL`) to create or assign the default team `admin` on a real deployment.
