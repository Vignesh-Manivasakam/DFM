# Backlog: all epics and stories

Single source of truth for story IDs, status, size and dependencies. Product: **A** = 2D drawing review, **B** = 3D model review, **both** = shared platform.
Status: R = READY, BD = BLOCKED-BY-DATA, DN = DECISION-NEEDED. A story built on a PROVISIONAL decision is still R; it names the decision.

Build order is the order of the table. Epics after EPIC-03 can proceed in parallel tracks (see §2).

## 1. Stories

| ID | Title | Epic | Prod | St | Size | Depends on |
|---|---|---|---|---|---|---|
| US-001 | Backend skeleton with custom User model and health endpoint | 01 Foundation | both | DONE | S | — |
| US-002 | Frontend skeleton showing API health | 01 | both | DONE | S | 001 |
| US-003 | Local Postgres and Redis, env-based settings | 01 | both | DONE | S | 001 |
| US-004 | Lint, format, typecheck and task commands | 01 | both | DONE | S | 001, 002 |
| US-005 | Playwright harness, dev seed command, smoke test | 01 | both | DONE | S | 002, 003, 010 |
| US-006 | AI provider adapter (fake, frontier, local) | 01 | both | DONE | M | 001 |
| US-007 | Job wrapper and Celery configuration | 01 | both | DONE | S | 003 |
| US-008 | Foundation code hygiene and D-29/D-35 settings alignment | 01 | both | R | S | 003, 004, 006 |
| US-010 | Session login, logout and current user API | 02 Identity & shell | both | R | S | 001, 003 |
| US-011 | Login page, auth guard and CSRF-aware API client | 02 | both | R | S | 002, 010 |
| US-012 | App shell: top bar, avatar menu, left rail | 02 | both | R | S | 011 |
| US-013 | Settings layout and profile page | 02 | both | R | M | 012 |
| US-014 | Organisation single sign-on | 02 | both | R (D-24) | M | 010 |
| US-020 | Teams, memberships and drives created at first login | 03 Teams & roles | both | R | M | 010 |
| US-021 | Role permissions module and team API | 03 | both | R | M | 020 |
| US-022 | Team settings page: members, roles, remove | 03 | both | R | M | 021, 013 |
| US-023 | Add team member by email | 03 | both | R | M | 022 |
| US-024 | Leave team with last-admin guard | 03 | both | R | S | 021 |
| US-030 | ReviewFile and version models, PDF upload API | 04 File library | both | R | M | 020 |
| US-031 | Upload dropzone with type and size validation | 04 | both | R | S | 030, 012 |
| US-032 | File list API and page with search, filters, sort, paging | 04 | both | R | M | 030, 012 |
| US-033 | Folders and breadcrumbs | 04 | both | R | M | 032 |
| US-034 | Drive switching (Team / My drive) | 04 | both | R | S | 032 |
| US-035 | Rename, trash, restore, permanent delete | 04 | both | R | M | 032 |
| US-036 | Upload a new version | 04 | both | R | S | 030 |
| US-037 | DXF upload with background conversion to PDF | 04 | A | R | M | 030, 007 |
| US-038 | Authenticated file download endpoints | 04 | both | R | S | 030 |
| US-039 | ZIP bulk upload | 04 | both | DN (OQ-19) | M | 030 |
| US-040 | 2D viewer: render PDF pages, page navigation, zoom | 05 2D viewer | A | R | M | 038, 032 |
| US-041 | Viewer header and version switcher | 05 | both | R | S | 040, 036 |
| US-042 | Percent-coordinate overlay for pins and clouds | 05 | A | R | S | 040, 050 |
| US-043 | Title-block readout with hover highlight | 05 | A | R | M | 040, 072 |
| US-050 | Comment and reply models, list comments API | 06 Comments | both | R | M | 030 |
| US-051 | Pin tool: create a pin comment | 06 | A | R | M | 050, 042 |
| US-052 | Cloud tool: drag to create a revision cloud | 06 | A | R | M | 051 |
| US-053 | Comments sidebar with filters and selection | 06 | both | R | M | 050, 042 |
| US-054 | Threaded replies | 06 | both | R | S | 053 |
| US-055 | Resolve and reopen comments | 06 | both | R | S | 053 |
| US-056 | Edit and delete own comments and replies | 06 | both | R | S | 053 |
| US-057 | Emoji reactions on comments and replies | 06 | both | R | S | 054 |
| US-058 | Carry open comments to a new version | 06 | both | R | M | 036, 053 |
| US-059 | Annotated PDF export | 06 | A | R | M | 053, 038 |
| US-060 | AI run model, lifecycle, status API (fake provider) | 07 AI runs & usage | both | R | M | 006, 007, 030 |
| US-061 | Usage ledger and team usage API | 07 | both | R | S | 060, 021 |
| US-062 | Team AI quotas | 07 | both | R (D-27) | S | 061 |
| US-063 | Usage page | 07 | both | R | S | 061, 013 |
| US-070 | Page rasterisation for AI input | 08 2D AI review | A | R | S | 030 |
| US-071 | 2D review prompt, output schema and provider call | 08 | A | R | M | 060, 070 |
| US-072 | Turn findings into comments and an AI review decision | 08 | A | R | M | 071, 050 |
| US-073 | Run-review dialog, progress polling, results refresh | 08 | A | R | M | 072, 053 |
| US-074 | Finding feedback (up/down) and dismiss | 08 | both | R | S | 053, 072 |
| US-075 | Failed runs and retry | 08 | both | R | S | 073 |
| US-076 | Ask Assistant with @ai in a reply | 08 | both | R | M | 054, 057, 060 |
| US-077 | Quick screening review mode (`quick`) | 08 | A | R | S | 073, 008 |
| US-078 | Multi-page findings navigation | 08 | A | R | S | 073 |
| US-080 | Review profile model and CRUD API | 09 Profiles & references | both | R | M | 021 |
| US-081 | Review profiles settings page | 09 | both | R | M | 080, 013 |
| US-082 | Starter profile library | 09 | both | R (D-32) | S | 080 |
| US-083 | Profile drafting wizard | 09 | both | R | M | 081, 006 |
| US-084 | Reference library: upload, list, delete PDFs | 09 | both | R | S | 021, 013 |
| US-085 | Use reference documents in reviews with citations | 09 | both | R (D-29) | M | 084, 071, 008 |
| US-086 | Profile picker in the run dialog | 09 | both | R | S | 073, 080 |
| US-090 | Human review decision on a version | 10 Review & checklists | both | R | M | 072 |
| US-091 | Review requests to teammates | 10 | both | R | M | 090, 093 |
| US-092 | Checklist templates and settings page | 10 | both | R | M | 021, 013 |
| US-093 | Checklist on a version with ticks | 10 | both | R | M | 092, 040 |
| US-094 | Email notification on new review | 10 | both | DN (OQ-20) | S | 090 |
| US-100 | STEP upload and conversion job skeleton | 11 3D ingestion | B | R | S | 030, 007 |
| US-101 | STEP to GLB with face map and model info | 11 | B | R | M | 100 |
| US-102 | Geometry summary for AI review | 11 | B | R | M | 101 |
| US-103 | 3D AI review with face-referenced findings | 11 | B | R | M | 102, 060, 072 |
| US-104 | Model info panel | 11 | B | R | S | 110 |
| US-110 | 3D viewer: load GLB, orbit, view cube, home | 12 3D viewer | B | R | M | 101, 041 |
| US-111 | Face hover and click highlight | 12 | B | R | M | 110 |
| US-112 | Create a comment on a 3D face | 12 | B | R | M | 111, 050 |
| US-113 | 3D pins with occlusion fade and sidebar sync | 12 | B | R | M | 112, 053 |
| US-114 | Show 3D AI findings on faces | 12 | B | R | S | 103, 113 |
| US-120 | Share a file with teammates | 13 Sharing & containers | both | R (D-30) | M | 032, 023 |
| US-121 | Link sharing and guest view | 13 | both | OUT-OF-SCOPE (D-30) | M | 120 |
| US-122 | Packages (model + drawings) | 13 | both | R | M | 032, 090, 100 |
| US-123 | Sheet sets (multi-sheet sets) | 13 | A | R | M | 030, 059, 090 |
| US-124 | Revision compare | 13 | both | DN (OQ-21) | M | 041 |
| US-130 | Operator admin | 14 Operations | both | R | S | 060, 021 |
| US-131 | Backup and restore | 14 | both | R | S | 003 |
| US-132 | Production-like deployment | 14 | both | R (D-25) | M | 007, 004 |
| US-133 | Security and permission test sweep | 14 | both | R | M | 035, 056, 073, 081, 112 |
| US-134 | Large-file performance check | 14 | both | R | S | 040, 110 |
| US-140 | AI evaluation harness | 15 Evaluation & spikes | both | R | M | 006 |
| US-141 | Spike: 2D finding localisation | 15 | A | R | M | 140, 070 |
| US-142 | Spike: 3D face packaging | 15 | B | R | M | 001 |
| US-143 | Spike: 3D review content quality | 15 | B | R | M | 102, 140 |
| US-144 | Spike: local model benchmark | 15 | both | R | M | 140 |
| US-145 | Spike: Autodraft feasibility | 15 | B | R (D-31) | M | 101, 140 |
| US-160 | Autodraft: generate a drawing from STEP | 16 Generation | B | R (D-31) | M | 145 |
| US-161 | Drawing document model and versioned sync | 16 | B | R (D-31) | M | 030 |
| US-162 | Drawing editor UI | 16 | B | R (D-31) | M | 161 |
| US-163 | Drawing document exports | 16 | B | R (D-31) | M | 161 |

**Totals:** 97 stories in 16 epics. DONE 7 · READY 86 · BLOCKED-BY-DATA 0 · DECISION-NEEDED 3 · OUT-OF-SCOPE 1.

## 2. Parallel tracks

```
EPIC-01 → EPIC-02 → EPIC-03 → EPIC-04 ─┬─ Track A: 05 → 06 → 07 → 08 → 09 → 10
                                       ├─ Track B: 11 → 12  (after US-030, US-007, US-041)
                                       ├─ Track E: 15 spikes  (US-142 can start right after US-001)
                                       └─ 14 operations (any time after its deps)
EPIC-13 and EPIC-16 wait for captures or decisions.
```

**First runnable milestones**
- M1 (after US-013): log in, see the shell and settings.
- M2 (after US-040): upload a PDF and view it.
- M3 (after US-055): manual 2D review with pins, clouds, replies, resolve.
- M4 (after US-073): AI review end to end with the fake provider; with a frontier key in eval.
- M5 (after US-113): upload STEP, view in 3D, comment on faces.

## 3. Phase 1 inventory mapping

Every row of the Phase 1 inventory (`docs/replica-plan.md` §3) maps to a story or is out of scope. See `plan/03-testing/traceability-matrix.md` §1.
