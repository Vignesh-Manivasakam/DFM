# Replica Plan: Feasibility, Gaps, and Build Shape

**Date:** 2026-11-06
**Scope:** Planning and feasibility only. No code, no tech-stack choices, no legal conclusions.
**Inputs analysed (all read in full and cross-checked):**

| Short ref | File | Size |
|---|---|---|
| **P1** | `CLEARHANDOFF_REPLICATION_ARCHITECTURE_REPORT.md` | 1,763 lines |
| **P2** | `AUTHENTICATED_FEATURES_ARCHITECTURE_REPORT.md` | 437 lines |
| **P3** | `LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md` | 483 lines |

References look like `P3 §2.3`, meaning file P3, section 2.3.

**Evidence labels used throughout**
- **OBSERVED**: stated directly in one of the files. This does *not* mean the claim is true about the live product. It means the file says so. Where the file's own method makes a claim doubtful, I say so.
- **INFERRED**: reasoned from evidence in the files. The source is named.
- **ASSUMED**: no evidence in the files.

**Confidence ratings (for Sections 3 and 4)**
- **High**: seen in live traffic (P3), with request and response payloads, or consistent across two or more files at payload level.
- **Medium**: an endpoint or payload is documented in one file (bundle analysis or public docs) but was never exercised live, or the live capture is only partial.
- **Low**: only a name, chunk, or endpoint path; or the files contradict each other.
- **Unknown**: mentioned with no usable detail, or not mentioned at all.

---

## 1. What the files contain

### 1.1 Inventory

**P1: "ClearHandoff Replication & Enterprise Production Architecture Report"** (Phase 1)
- **Covers:** public site crawl (marketing, 16 help articles, security page, 12 blog posts, pricing), file formats and size limits, the full text of 13 2D and 4 3D review profiles, a 19-endpoint public REST API v1 with two schemas (`V1Finding`, `V1Comment`), pricing and credit tables, client bundle observations (P1 §3), and then long sections of *designed* architecture (P1 §4–§8: CV/OCR pipeline, B-Rep feature mining, `_FACE_ID` shader, multi-agent DAG, microservices, GPU sizing).
- **How produced:** the file says it came from a crawl, a fetch of the OpenAPI schema, and "REA" bundle decompilation by an automated agent team (P1 header, §1.2, §1.3). It splits its content into "Category A" (verified) and "Category B" (deduced).
- **Completeness and reliability:** broad on public facts, but **about 55% is deduction by the file's own count** (P1 §9.2). P1 §4–§8 describe how a team *could* build the product, not how ClearHandoff works. Several snippets labelled "verbatim" are contradicted by P2 and P3 (see 1.3). P1's "verbatim" code should be read as reconstruction, not captured source. Help-article contents beyond the review profiles (sharing, team, checklists, reviews, packages, binders, drawing, Pen, text-to-drawing) are **listed but not captured**.

**P2: "Authenticated Features Architecture & Reverse Engineering Report"** (Phase 2)
- **Covers:** the bundle chunk map (P2 §1), an internal `/api/...` client SDK with 13 service groups (P2 §2), 4 built-in "guest" profile prompts (P2 §3), 2D pin and revision-cloud math (P2 §4), 3D datum picking (P2 §5), a recommended stack (P2 §6), and a reconciliation table against P1 (P2 §8).
- **How produced:** static analysis of production JS bundles plus a pre-login probe. **The login attempt failed**: the file says the browser handshake stayed at `waiting_for_user_login` with `authenticated: false` (P2 Executive Summary). Nothing in P2 was exercised while logged in, despite its "Certified Authentic / 100%" status line.
- **Completeness and reliability:** an endpoint *map* that is useful but unverified. It says "22+ service domains" but only details 13 (P2 Executive Summary vs §2). Some payloads look generic or guessed, e.g. packages `{ supplier_id, comments, quote_details }` (P2 §2.10), roles `"Admin" | "Reviewer" | "Viewer"` (P2 §2.13), and odd "aliases" (`/api/team/` vs `/api/teams/`). There are internal contradictions too: the P2 §5 diagram uses `mesh.geometry.attributes._FACE_ID`, while P2 §8.3 says face identity comes from mesh *names*.

**P3: "Live Transactions & Frontend-Backend Orchestration Report"** (Phase 3)
- **Covers:** live, logged-in captures of request and response payloads for: PDF upload, review-profile drafting, a deep AI review, finding payloads, an `@pen` reply, resolve, 3D `model-info`, a 3D review summary, one drawing-document sync operation, an Autodraft status document (excerpt), and the AI-usage ledger.
- **How produced:** an authenticated Chrome DevTools session on a trial account (P3 header).
- **Completeness and reliability:** **the most trustworthy file**, because it holds real payloads with IDs and timestamps. It is **narrow**: one happy-path run per flow, no error states, no screenshots, and several excerpts ("Key Sub-Trees Returned", P3 §2.8). It also overclaims in places. Examples: it names "generalist, welds, GD&T" analyzers, but the payload shows only `["generalist"]` (P3 §1.1 vs §2.3). It says a 👀 reaction is added, but no reaction appears in the captured response (P3 Executive Summary vs §2.4).

**Common to all three:** no screenshots, no screen recordings, no HAR files, no UI layouts or copy, no error responses, no permission-denied cases, no email or notification evidence. The files say evidence artefacts exist (e.g. `evidence/handshake_status.json`, P2 Executive Summary), but none are in this folder.

### 1.2 The products identified

| | Finding | Label |
|---|---|---|
| **Product A** | **ClearHandoff** (SankeyArt GmbH, Bremen). AI first-pass review of 2D engineering drawings (PDF/DXF) and 3D CAD models (STEP): findings pinned to drawing coordinates or 3D faces, threaded comments, an AI assistant "Pen" (`@pen`), review profiles, Autodraft (STEP→2D drawing), a vector drawing editor, binders, packages, checklists, team seats, and credit-based billing. | OBSERVED (P1 §1.1, §2.1; P2 §1; P3 Executive Summary) |
| **Product B** | **Not present in any file.** All three files concern ClearHandoff only. | OBSERVED (absence, after a full read) |

**Working assumption (ASSUMED):** you may have meant ClearHandoff's two product lines, (a) **2D Drawing Review** (`/en/`) and (b) **3D CAD Review + Autodraft/Drawing Editor** (`/en/cad-review/`, `/en/help/autodraft/`), which P1 §2.1 lists as separate landing areas. Section 2 uses this split so the merge analysis is still useful. **If Product B is a different vendor's product, every Product B row in this plan is Unknown, and capturing it is the top priority (Gap G0).**

### 1.3 Cross-file overlaps and contradictions

| Topic | P1 says | P2 says | P3 (live) says | Resolution for planning |
|---|---|---|---|---|
| 3D face identity | One monolithic mesh, `_FACE_ID` vertex attribute, shader uniform `u_activeFaceId` (P1 §1.4, §3.9, §6) | Meshes named `face-${id}`, standard raycast (P2 §8.3); but its own diagram uses `_FACE_ID` (P2 §5) | `model-info` reports `faces: 10` per part (P3 §2.6); mesh structure not captured | **Unresolved.** Capture the GLB (G9). |
| Pin centring | `matrix(1,0,0,1,-12,-12)`, a 24px pin (P1 §3.3) | `translate(-50%,-50%)` (P2 §4.1) | Not captured | Unresolved, minor. Both use % coordinates, and that part is consistent. |
| Cloud scallop step | Default `stepSize = 16`, normalisation inline (P1 §3.4) | `max(6, 0.012·max(w,h))`, separate normaliser (P2 §4.2) | Not captured | Unresolved, minor. The algorithm shape agrees. |
| HTTP client | Fetch + CSRF interceptor (P1 §3.1) | Axios (P2 §1) | CSRF header + session cookie observed (P3 §2.1) | Session + CSRF is High; the library doesn't matter. |
| Review status path | Frontend "verbatim" polls `/drawings/{id}/ai-review/{run}/` (P1 §3.10), which is the public v1 path | `/api/ai-review/{id}/status/` (P2 §2.3) | `/api/ai-review/{id}/status/` (P3 §2.3) | P3 wins. P1's "verbatim" frontend code is unreliable. |
| Feedback vote | n/a | `{ vote: 1 \| -1 }` (P2 §2.8) | `{ vote: "up" }` (P3 §1.1, diagram only, no response body) | Unresolved; capture (G6). |
| Upload path | Public API multipart (P1 §2.9) | Presigned `direct-upload` → `POST /api/drawings/` with `upload_key` (P2 §2.2) | `POST /api/drawings/` multipart with file (P3 §2.1) | Both may exist; trigger conditions unknown (G4). |
| Storage region | US-East default, EU-Central for Scale (P1 §2.5) | "AWS S3 Frankfurt" (P2 §6) | `s3.us-east-2` URL (P3 §2.1) | P3 contradicts P2. Not important to the build. |
| 2D coordinate generation (server) | 6-stage CV/OCR + entity-ID grounding (P1 §4, Category B) | Says this was "refuted" because the client uses % (P2 §8.1) | Findings arrive with `x_percent`/`y_percent` (P3 §2.3) | Client-side % is High. **How the server produces the coordinates is Unknown.** P2's "refutation" doesn't follow: client storage format says nothing about server method. |
| Review latency | Docs: 2–5 min, ~1 min for 1 page (P1 §2.3); designed 10–13 s (P1 §7.2) | n/a | Deep review took **34 s** (P3 §2.3); 3D review 4.9 s (P3 §2.6) | Use P3 as the reference measurement (one sample). |
| Analyzer set | 4 agents: GD&T, DFM, stack-up, hygiene (P1 §7, deduced) | n/a | `from_analyzers: ["generalist"]` only (P3 §2.3) | The field implies more than one analyzer may exist; the set itself is Unknown. |
| LLM | Pen 2.2 = GPT-6 Astra (P1 §2.4, from blog) | n/a | `ai_model: "gpt"`, `pen_version: "2.2"`; profile drafting `gpt-6-luna` (P3 §2.2–2.3) | Consistent enough. Doesn't matter to the replica. |
| Credits | Trial 20 credits; deep review 10; `@pen` free (P1 §2.11) | Binder light = 2 credits/sheet (P2 §2.9) | Review charged 10 → 10 remaining (P3 §2.3). The ledger shows a **second** 10-credit usage at the same timestamp as the `@pen` reply, `credits_used: 0`, and a later 3D review "charged 10" although only 10 were left (P3 §2.6, §3) | **Ledger meaning is unclear and partly contradictory.** Capture (G12). |
| Profile catalogue | 13 2D + 4 3D (docs, P1 §2.6–2.7) | 4 `guest-*` in bundle (P2 §3), same text as 4 of P1's | Custom profile created via `review-onboarding` (P3 §2.2) | Consistent. `review-onboarding` endpoints are **missing from P2's SDK map**, which shows the map is incomplete. |
| Endpoints only in P3 | — | — | `POST /api/review-onboarding/draft/`, `/profile/`; `GET/POST /api/step-generation/examples/{name}/...`; `POST /api/drawing-documents/` | P2's "complete SDK" is incomplete. |
| Datum headers | n/a | `x-datum-guess` / `x-datum-faces` as "headers/metadata" (P2 §5) | Datums appear in the Autodraft `assumptions` body (P3 §2.8); no headers captured | Transport is Unknown. |

---

## 2. Combined-application view

Because Product B is absent (1.2), this section treats **A1 = 2D Drawing Review** and **A2 = 3D CAD Review + Autodraft + Drawing Editor** as the two "products". This is an ASSUMED framing. Merge decisions that apply to *any* second product are marked ★.

### 2.1 Shared capabilities (used by both A1 and A2)
- Accounts, session login, Google sign-in, profile (P2 §2.1). OBSERVED
- Files with versions in folders/drives, trash (P2 §2.2). OBSERVED (bundle)
- AI review runs with status polling, summary, recommendation, credits charged (P3 §2.3, §2.6). OBSERVED
- Review profiles, with a separate 3D set (`file_kind`, P3 §2.2; P1 §2.7). OBSERVED
- Comments, threads, resolve, `@pen` (P3 §2.4–2.5). 3D comments are INFERRED from P1 §3.7 and P2 §2.8 ("3D face annotations").
- One credit pool and ledger, one team, one subscription (P3 §3; P1 §2.11). OBSERVED
- Sharing via `share_token` (P3 §2.1). OBSERVED

### 2.2 Unique to A1 (2D)
PDF/DXF viewer with % pins and revision clouds; title-block readout; binders (>10 pages); annotated PDF export; checklists (likely 2D-oriented, INFERRED from `versions/{id}/checklist`, P2 §2.11).

### 2.3 Unique to A2 (3D and generation)
STEP→GLB conversion and 3D viewer; face picking and datums; 3D DFM review with size-based pricing; mating checks; Autodraft (STEP→drawing); vector drawing editor with sync and DXF/SVG/PDF export; text-to-drawing.

### 2.4 Merge conflicts and decisions

| Area | Conflict or decision | Evidence |
|---|---|---|
| ★ Identity | One login across both products? Internal SSO instead of email/password + Google? Enterprise SSO exists only on ClearHandoff's top tier. | P2 §2.1; P1 §2.11 |
| ★ Tenancy | ClearHandoff has users → team → seats, plus "drives" and folders. A second product may model organisations differently. Pick one tenancy model. | P2 §2.2, §2.13 |
| ★ Roles | Role names in P2 are unverified. A merged role matrix must be designed, not copied. | P2 §2.13 (Low) |
| ★ Navigation | ClearHandoff uses separate entry points for drawings, 3D, Autodraft, binders, packages (chunk map P2 §1). Decide whether the merged app is file-centric (one library, viewer chosen by type) or tool-centric. | P2 §1 |
| Data model: "file" | Drawings, models, binders, packages, and drawing-documents are separate resources with separate endpoints (P2 §2). `kind: "drawing"` on the drawing resource (P3 §2.1) suggests one table for several kinds (INFERRED). Decide on one "document" abstraction vs separate types. | P2 §2; P3 §2.1 |
| Data model: annotations | 2D comments use `page/x_percent/y_percent`. 3D comments use `point/normal/face/camera` (P1 §3.7, Medium). Decide on one comment entity with a location sub-type. | P1 §2.9, §3.7 |
| AI review contract | 2D and 3D reviews share status, summary, recommendation, credits; finding location differs. The 3D finding payload was never captured. | P3 §2.3, §2.6 |
| ★ Billing | Credits are the cross-product currency (2D=10, 3D=10–140, text-to-drawing=10, light=2/sheet). For an internal tool, decide: real billing, internal chargeback quotas, or no metering. | P1 §2.11 |
| ★ Settings | Profile, team, subscription, billing settings, review profiles, checklists all live in different places. A merged settings IA is needed. | P2 §2.1, §2.11–2.13 |
| Public API | ClearHandoff exposes a v1 API with Bearer keys for 2D only (P1 §2.9 has no 3D endpoints). Decide whether the replica needs an external API at all. | P1 §2.9 |
| Real-time | ClearHandoff polls (P1 §3.10; P3 polling loops). Drawing-document `state?since=` returns `presence` (P3 §2.7), which is polled presence. A second product might push updates. Choose one model. | P3 §1.1, §2.7 |

---

## 3. Feature and page inventory with confidence

Product column: **A1** = 2D review, **A2** = 3D/Autodraft/Editor, **A** = shared or platform. "Basis" refers to the claim *about the product's existence and behaviour* as stated.

### 3.1 Identity, account, team

| # | Feature / page / flow | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 1 | Session-cookie + CSRF authentication | A | High | P3 §2.1 (headers) | OBSERVED |
| 2 | Email/password login | A | Medium | P2 §2.1 | OBSERVED (bundle only) |
| 3 | Email-exists check (progressive sign-up) | A | Medium | P2 §2.1, §7 (probe returned `exists:false`) | OBSERVED |
| 4 | Registration | A | Low | P2 §2.1 (payload has "...") | OBSERVED, incomplete |
| 5 | Google One-Tap sign-in | A | Medium | P2 §2.1 | OBSERVED (bundle) |
| 6 | Profile edit + avatar upload | A | Medium | P2 §2.1 | OBSERVED (bundle) |
| 7 | Countries / VAT list | A | Low | P2 §2.1 | OBSERVED (bundle) |
| 8 | Logout | A | Medium | P2 §2.1 | OBSERVED (bundle) |
| 9 | SSO/SAML (Enterprise tier) | A | Low | P1 §2.11 | OBSERVED (pricing page) |
| 10 | API key management (Bearer `ch_...`) | A | Unknown | P1 §2.9 gives only the auth scheme; no UI or endpoint | INFERRED that a key UI exists |
| 11 | Team members list, invites, role change, remove, leave | A | Low | P2 §2.13 (role values unverified) | OBSERVED (bundle) |
| 12 | Team AI-usage ledger | A | High (shape) / Low (meaning) | P3 §3 | OBSERVED |
| 13 | Seat management | A | Medium | P1 §2.11; P2 §2.12 | OBSERVED |

### 3.2 Files, library, versions

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 14 | Drawing library: list, search, status/owner/folder/drive filters, paging | A | Medium | P2 §2.2 | OBSERVED (bundle) |
| 15 | Folders and "drives" | A | Low | P2 §2.2 (query params only) | OBSERVED, no model |
| 16 | PDF upload (multipart) creating drawing + version 1 | A1 | High | P3 §2.1 | OBSERVED |
| 17 | Presigned direct upload | A | Medium | P2 §2.2 | OBSERVED (bundle) |
| 18 | DXF upload with async conversion to PDF (`pdf_status`) | A1 | Medium | P1 §2.2, §3.10 | OBSERVED (docs) |
| 19 | ZIP bulk upload | A | Low | P1 §2.2; P2 §2.2 | OBSERVED |
| 20 | File-size limits (PDF 20 MB, DXF 5 MB, STEP 500 MB, review 42.5 MB, Autodraft 50 MB, reference doc 25 MB) | A | Medium | P1 §2.3 (bundle variable names are unminified, which is doubtful) | OBSERVED |
| 21 | Unsupported formats rejected (DWG, IGES, STL, native CAD) | A | Medium | P1 §2.2 (FAQ, docs quotes) | OBSERVED |
| 22 | New version upload | A | Medium | P2 §2.2; P1 §2.9 #6 | OBSERVED |
| 23 | Version payload (`version_number`, `page_count`, `comment_count`, `has_successful_ai_review`, signed file URL) | A | High | P3 §2.1 | OBSERVED |
| 24 | Rename / delete drawing | A | Medium | P1 §2.9 #4–5 | OBSERVED (OpenAPI) |
| 25 | Trash, restore, permanent delete | A | Medium | P2 §2.2 | OBSERVED (bundle) |
| 26 | Download original PDF/DXF | A1 | Medium | P1 §2.9 #8–9 | OBSERVED |
| 27 | Annotated PDF export (pins + comment table) | A1 | Medium | P1 §2.2, §2.9 #10 | OBSERVED |
| 28 | Revision comparison ("reviews" help page) | A | Unknown | P1 §2.1 (title only) | OBSERVED (existence) |
| 29 | Approvals / sign-off list | A | Low | P1 §2.9 #7 | OBSERVED (OpenAPI) |

### 3.3 2D viewer and annotations

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 30 | PDF render with canvas + text layer + SVG layer + pin overlay | A1 | Medium | P1 §3.2; P2 §1 | OBSERVED (bundle) |
| 31 | Pins stored as `x_percent`/`y_percent` (0–100) per page | A1 | High | P1 §2.9 schema; P2 §4.1; P3 §2.3 | OBSERVED |
| 32 | Revision clouds (`shape: cloud`, width/height %) with scalloped path | A1 | Medium | P1 §2.9, §3.4; P2 §4.2 (parameters disagree) | OBSERVED |
| 33 | Pin colours by finding category | A1 | Low | P2 §4.1. No `type` field appears in live findings (P3 §2.3) | OBSERVED, unconfirmed |
| 34 | Title-block readout with hover highlight (`readout_data`, `bbox_percent`) | A1 | Low | P1 §3.5; P2 §2.3 `enable_readout` | OBSERVED (bundle) |
| 35 | Zoom/pan | A1 | Low | INFERRED from P1 §3.3 (scale invariance argument) | INFERRED |

### 3.4 AI review (2D) and profiles

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 36 | Trigger review on version with profile | A | High | P3 §2.3 | OBSERVED |
| 37 | Depth light/deep; `enable_readout` flag | A | Medium | P2 §2.3; deep is default (P3 §2.3 response with no depth sent) | OBSERVED / INFERRED default |
| 38 | Status polling (pending → completed); about 2 s interval | A | High (flow) / Medium (interval) | P3 §1.1, §2.3; P1 §3.10 | OBSERVED |
| 39 | `failed` / `running` states | A | Medium | P1 §2.9 #13; P2 §2.3 | OBSERVED (docs); never seen live |
| 40 | Finding payload: page, issue, x/y %, comment_id, confidence (High/Medium/Low), suggested_fix, from_analyzers | A1 | High | P3 §2.3; P1 §2.9 | OBSERVED |
| 41 | Review summary + recommendation (`request_changes`, `approve`) | A | High | P3 §2.3, §2.6 | OBSERVED (two values seen) |
| 42 | Findings materialised as comments (`comment_id`) | A1 | High | P3 §2.3; P1 §2.9 | OBSERVED |
| 43 | Review result cache (`cache_hit`, cache flush) | A | Low | P3 §2.3 field; P2 §2.7 | OBSERVED (field only) |
| 44 | Built-in profiles: 13 2D, 4 3D (full text) | A | High (text) | P1 §2.6–2.7; P2 §3 | OBSERVED |
| 45 | Profile-drafting wizard (focus, rules, don't-flag → LLM-drafted instructions, max 5000 chars) | A | High (API) / Unknown (UI) | P3 §2.2 | OBSERVED |
| 46 | Profile list / edit / delete / reorder (`position`, `is_starter`) | A | Low | P1 §2.9 #11 (list); P3 §2.2 fields | OBSERVED (fields) / INFERRED (operations) |
| 47 | Reference documents attached to profiles | A | Low | P1 §2.3 (25 MB limit only) | OBSERVED (limit only) |
| 48 | Custom instructions per run (no profile) | A | Medium | P1 §2.9 #12 | OBSERVED (OpenAPI) |
| 49 | Batch review (≤20) and batch status | A1 | Medium | P1 §2.9 #14–15 | OBSERVED (OpenAPI) |
| 50 | How the server generates finding coordinates | A1 | Unknown | P1 §4 is design, not observation; P2 §8.1 non sequitur | ASSUMED |

### 3.5 Comments and Pen

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 51 | List comments for version | A | Medium | P3 §1.1 (call shown, body not); P2 §2.8 | OBSERVED |
| 52 | Create manual pin / cloud | A | Medium | P2 §2.8 | OBSERVED (bundle) |
| 53 | Edit / delete comment | A | Medium | P2 §2.8 | OBSERVED (bundle) |
| 54 | Reply in thread | A | High | P3 §2.4 | OBSERVED |
| 55 | `@pen` mention → AI reply in about 6 s; `ai_questions_remaining` counter | A | High | P3 §2.4 | OBSERVED |
| 56 | 👀 reaction while Pen is working | A | Medium | P3 Executive Summary, §1.1 (not in payload) | OBSERVED (narrative only) |
| 57 | Resolve | A | High | P3 §2.5 | OBSERVED |
| 58 | Reopen; dismiss AI finding (`dismissed` status) | A | Medium | P2 §2.8; P1 §2.9 status enum | OBSERVED |
| 59 | Thumbs vote on finding | A | Medium | P3 §1.1 vs P2 §2.8 (format conflict) | OBSERVED, conflicting |
| 60 | Emoji reactions | A | Low | P2 §2.8 | OBSERVED (bundle) |
| 61 | Ask Pen via public API (async question) | A1 | Medium | P1 §2.9 #16–17 | OBSERVED (OpenAPI) |
| 62 | How the AI reply reaches the client (which poll/refetch) | A | Unknown | P3 §2.4 says "comment updated"; no request shown | ASSUMED polling |

### 3.6 3D CAD

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 63 | STEP upload + server conversion to GLB (`glb_status`) | A2 | Medium | P1 §2.2, §3.6, §3.10 | OBSERVED (docs/bundle) |
| 64 | `model-info`: tree, parts (name, faces), stats, unit, PMI | A2 | High | P3 §2.6 | OBSERVED |
| 65 | 3D viewer (orbit, Draco/meshopt decode) | A2 | Medium | P1 §3.1, §3.6 | OBSERVED (bundle) |
| 66 | Click face → comment with point/normal/face/camera | A2 | Medium | P1 §3.7 | OBSERVED (bundle, "verbatim" questionable) |
| 67 | Pin occlusion fade (opacity 0.25) | A2 | Low | P1 §3.8 | OBSERVED (bundle) |
| 68 | Face-identity mechanism | A2 | Low | P1 §6 vs P2 §8.3 | Contradictory |
| 69 | 3D AI review (summary, recommendation, credits) | A2 | Medium | P3 §2.6 (summary only) | OBSERVED |
| 70 | 3D finding payload (face refs, location) | A2 | Unknown | not captured anywhere | — |
| 71 | 3D credits by file size (10–140) | A2 | Medium | P1 §2.11; P3 §2.6 (10 at small size) | OBSERVED |
| 72 | Replace model file | A2 | Low | P2 §2.2 | OBSERVED (bundle) |
| 73 | Assembly tree / multi-part | A2 | Low | P3 §2.6 (single part seen); P1 §2.7 assembly profile | OBSERVED (partial) |
| 74 | Mating check (two versions, clash results) | A2 | Low | P2 §2.4 | OBSERVED (bundle) |
| 75 | PMI display | A2 | Low | P1 §2.2; P3 §2.6 (`pmi: []`) | OBSERVED (empty) |

### 3.7 Autodraft, drawing editor, generation

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 76 | Autodraft from example STEP (preview, generate, poll, document) | A2 | High (flow) / Medium (document) | P3 §1.2, §2.8 (excerpt) | OBSERVED |
| 77 | Autodraft from own STEP (form-data: step_file, language, datums, part, profile) | A2 | Medium | P2 §2.6 | OBSERVED (bundle) |
| 78 | Faces preview image | A2 | Medium | P2 §2.6; P3 §1.2 | OBSERVED |
| 79 | Assumptions (threads, datums, dimensioning) with `source: guess` | A2 | Medium | P3 §2.8 | OBSERVED |
| 80 | Datum A/B/C picking on faces | A2 | Medium | P2 §5; P3 §2.8 | OBSERVED (bundle + body) |
| 81 | `model_tier` (free vs paid model quality) | A2 | Low | P3 §2.8 | OBSERVED (field) |
| 82 | Save generated drawing as drawing-document | A2 | Medium | P3 §1.2 | OBSERVED (diagram) |
| 83 | Drawing-document sync (base_version + path/value changes → new version) | A2 | High (one op) | P3 §2.7 | OBSERVED |
| 84 | `apply-ops` endpoint | A2 | Low | P2 §2.5 | OBSERVED (bundle) |
| 85 | Concurrent-edit conflict handling | A2 | Unknown | not captured | — |
| 86 | Presence list | A2 | Low | P3 §2.7 (`presence: []`) | OBSERVED (empty) |
| 87 | Export DXF / SVG / PDF | A2 | Medium | P2 §2.5 | OBSERVED (bundle) |
| 88 | Drawing editor UI (tools, title-block editing) | A2 | Unknown | P2 §1 chunk name; P1 §2.1 help title | OBSERVED (existence) |
| 89 | Text-to-drawing (10 credits) | A2 | Low | P1 §2.1, §2.11; P2 §1 | OBSERVED |
| 90 | JSON-to-drawing page | A2 | Low | P2 §1 | OBSERVED (chunk name) |

### 3.8 Collaboration containers

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 91 | Share link / guest access (`share_token`) | A | Low | P3 §2.1; P2 §2.9; P1 §2.11 "free guest reviewers" | OBSERVED (token only) |
| 92 | Binders (multi-sheet sets, >10 pages split, per-sheet sign-off, light review, export) | A1 | Low | P1 §2.3; P2 §2.9 | OBSERVED |
| 93 | Packages (STEP + drawings, publish, supplier reviews) | A | Low | P1 §2.2; P2 §2.10 (payloads doubtful) | OBSERVED |
| 94 | Checklists (company rules, attach to version, tick items) | A | Low | P2 §2.11; P1 §2.1 | OBSERVED (bundle) |
| 95 | Notifications (in-app or email) | A | Unknown | none | — |

### 3.9 Billing, plans, admin, API

| # | Feature | Product | Conf. | Evidence | Basis |
|---|---|---|---|---|---|
| 96 | Plans: Trial (20 credits), Pro, Scale, Enterprise | A | Medium | P1 §2.11 | OBSERVED (pricing page) |
| 97 | Credit costs per action | A | Medium | P1 §2.11; P3 §2.3, §3 | OBSERVED |
| 98 | Stripe checkout, portal, seats preview, pack purchase, cancel/reactivate | A | Medium | P2 §2.12 | OBSERVED (bundle) |
| 99 | Billing settings (VAT, address) | A | Medium | P2 §2.12 | OBSERVED (bundle) |
| 100 | Behaviour at 0 credits / overage | A | Unknown | P3 §3 has `overage_used` field only | — |
| 101 | Public REST API v1 (19 endpoints, rate limits) | A1 | Medium | P1 §2.9 | OBSERVED (OpenAPI) |
| 102 | Webhooks | — | Medium (absent) | P1 §2.10 | OBSERVED (absence) |
| 103 | CAD/PLM integrations | — | Medium (waitlist only) | P1 §2.10 | OBSERVED |
| 104 | Internal evals, autodraft critiques, admin user list | A (staff) | Low | P2 §1, §2.7 | OBSERVED (chunk names); INFERRED staff-only |
| 105 | Hosting tiers, data retention, no-training policy | A | Medium | P1 §2.4–2.5 | OBSERVED (security page) |
| 106 | Navigation shell, dashboard/home, empty states, onboarding | A | Unknown | none | — |

---

## 4. Readiness by layer

| Layer | Confidence | Justification |
|---|---|---|
| **UI and layout** | **Low** | There is no screenshot, recording, wireframe, route list, or UI copy in any file. All UI knowledge is indirect: chunk names (P2 §1), the DOM layer stack of the 2D viewer (P1 §3.2), and pin CSS (P1 §3.3 vs P2 §4.1, which contradict). We know which pages exist (e.g. `DrawingEditor`, `MatingCheckPage`, `EvalsPage`) but not what they contain, how navigation works, or what any empty, loading, or error state looks like. ASSUMED that the UI must be redesigned or fully captured. |
| **Client-side behaviour and state** | **Medium** | Well supported: the percentage pin model (P1 §2.9, P2 §4.1, P3 §2.3), the polling pattern for reviews and conversions (P1 §3.10, P3 §1.1), and the cloud-path algorithm (P1 §3.4, P2 §4.2, parameters differ). 3D picking is partly supported (P1 §3.7). Missing: 3D face-identity mechanism (contradiction), how Pen replies appear, and editor interaction state. |
| **API contracts** | **Medium** for the core 2D loop, **Low** elsewhere | Live payloads exist for upload, review trigger/status/result, profile drafting, reply/`@pen`, resolve, `model-info`, sync, Autodraft status, AI usage (P3 §2). P1 §2.9 adds a public v1 contract with two schemas. Everything else in P2 §2 is an unverified bundle map with known omissions and doubtful payloads (P2 §2.10, §2.13). Error responses are absent everywhere. |
| **Data model** | **Low–Medium** | Entities are visible: drawing (`kind`, `share_token`), version, review run, finding, comment, review profile (`file_kind`, `is_starter`, `position`), drawing-document (versioned), Autodraft run, usage event (P3 §2). Missing: folder/drive, team/membership, binder/sheet, package, checklist/rules, approvals, 3D comment shape, and all relationships and cardinalities. INFERRED: `kind` suggests a polymorphic file table. |
| **Authentication and roles** | **Low** | Session cookie + CSRF is High (P3 §2.1). Login/Google/registration endpoints come from the bundle (P2 §2.1). Roles are entirely unverified (P2 §2.13), and no file shows any permission check, guest view, or 403. SSO is only a pricing-page line (P1 §2.11). |
| **Business rules and validation** | **Medium** | Documented: file-type and size limits (P1 §2.2–2.3), the binder split at >10 pages (P1 §2.3), credit costs by action and STEP size (P1 §2.11), the profile instruction limit of 5000 (P3 §2.2), the `@pen` quota counter (P3 §2.4), and confidence and status enums (P1 §2.9). None of the validation *failure* behaviour has been seen, and the credit ledger is internally inconsistent (P3 §3). |
| **Background jobs and notifications** | **Low** | Async jobs are clearly present: AI review, DXF→PDF, STEP→GLB, Autodraft, Pen replies (P1 §3.10, P3 §1). Their states (pending/running/completed/failed) are documented, and timing is measured once (34 s 2D, 4.9 s 3D, about 6 s Pen; P3). Retries, failure messages, timeouts, queues, and **all notifications and emails** are unknown. |
| **Integrations** | **Medium** (scope is small) | Integrations are limited by the product itself: no webhooks, CAD/PLM plugins are waitlist-only (P1 §2.10), there's a public API v1 (P1 §2.9), Google sign-in (P2 §2.1), Stripe (P2 §2.12), and an LLM provider (P3 §2.2–2.3). For the replica, external surface is small. |
| **Admin and settings** | **Low** | Endpoint names exist for profile, team, billing settings, checklists, review profiles (P2 §2). Staff-only pages (evals, admin user list) are seen only as chunk names (P2 §1). No settings page captured. |
| **Billing and plan limits** | **Medium** (rules) / **Low** (mechanics) | Prices, credit pools, and per-action costs are documented (P1 §2.11) and partly confirmed (P3 §2.3). Stripe-backed endpoints are mapped (P2 §2.12). Unknown: what happens at 0 credits, overage, how plan limits gate features (e.g. `model_tier: "free"`, P3 §2.8), and the ledger's meaning. |
| **Non-functional requirements** | **Low** | One timing sample per flow (P3), documented size limits (P1 §2.3), API rate limits (P1 §2.9), hosting and security claims (P1 §2.5). Nothing on concurrency, page performance, browser support, accessibility, localisation (only a `language: "en"` param, P3 §1.2), or uptime. P1 §8 sizing figures are design, not observations. |

### Overall verdict

**Start only part of the build, and collect more data in parallel.**

1. **Product B cannot be planned at all.** It is absent from the files. If it's a separate product, nothing about it is buildable yet.
2. **Ready to start now (at a workflow level):** the **2D drawing review loop**. That covers: upload PDF → view → run AI review → poll → findings as % pins and comments → reply, `@pen`, resolve; plus review profiles and a credit counter. Contracts for this loop are High-confidence (P3 §2.1–2.5). The UI must be designed fresh, because nothing visual was captured.
3. **Start as technical spikes only (not product build):** STEP→web mesh with stable face identity, AI finding localisation on 2D drawings, and Autodraft generation. These are the hardest parts, and the files contain *designs* (P1 §4–§7), not observed mechanics.
4. **Wait for data:** roles and permissions, sharing and guests, binders, packages, checklists, revision comparison, billing mechanics, notifications, settings, and the drawing editor UI.

---

## 5. Gap list and capture instructions

### 5.0 Capture protocol (applies to every gap below)

Do this manually, in your own browser. Don't use automated scripts against the products.

1. **Setup:** use Chrome or Edge. Open DevTools (F12) → **Network** tab. Tick **Preserve log** and **Disable cache**. In the filter, choose **Fetch/XHR** for API work (switch to "All" when capturing GLB/PDF downloads).
2. **For each flow:** clear the network log → start a **screen recording** (Windows: Win+Alt+R via Xbox Game Bar, or Snipping Tool's record mode) → perform the steps → stop the recording.
3. **Export:** right-click in the Network list → **Save all as HAR with content**. Name it `G<nn>-<flow>-<state>.har` (e.g. `G05-review-deep-failed.har`).
4. **Screenshots:** take a full-window screenshot of **every distinct screen and state** (empty, loading, populated, error, modal open). Name them `G<nn>-<screen>-<state>.png`. For long pages, use DevTools → Ctrl+Shift+P → "Capture full size screenshot".
5. **Payload notes:** for key calls, copy the request and response bodies (right-click request → Copy → Copy response) into a text file next to the HAR.
6. **Redaction before sharing:** HAR files contain your `sessionid` cookie and CSRF token. Before storing them in shared folders, remove `Cookie`, `Set-Cookie`, `X-CSRFToken`, and `Authorization` headers, and signed S3 URL query strings. Log out afterwards to end the session.
7. **Folder layout:** `captures/<product>/<gap-id>/` holding the HAR, PNGs, MP4, and a short `notes.md` with what you did and anything surprising.
8. **Use test files:** your own non-confidential test drawings and STEP files (or the vendor's built-in examples). Don't upload company drawings.

### 5.1 Gaps coverable with your trial access

Priority: **P0** = blocks planning, **P1** = blocks the first build phase, **P2** = blocks a later phase, **P3** = nice to have.

---

**G0. Product B is missing entirely (P0)**
- *Missing:* everything about the second product.
- *Why it matters:* the combined app, data model, identity, and navigation can't be designed without it. Half of the stated goal is unplannable.
- *Capture:*
  1. Tell me (or note) which product it is.
  2. Save its public pages (landing, pricing, help/docs index and every article, security, API docs) as PDF (Ctrl+P → Save as PDF).
  3. Log in. Take one screenshot of every top-level navigation item and every settings tab.
  4. For each core flow (create the main object, edit, share, delete), follow 5.0 and record a HAR plus screenshots.
  5. Write a one-page "objects and verbs" list: the main things users create, and what they can do with them.
  6. Note how it handles accounts, teams, roles, and billing, so it can be compared with Section 2.4.

**G1. No UI of any screen (P0)**
- *Missing:* layouts, navigation, copy, states.
- *Why:* the UI layer is rated Low. A build can't reproduce workflows without seeing them.
- *Capture (screenshot tour, about 1 hour):*
  1. After login, screenshot the landing screen. Then screenshot every item in the main navigation and sidebar, in order.
  2. For each list page (drawings, models, binders, packages, drawing documents, checklists, review profiles, team), capture the **empty state** (before you upload anything, if possible: do this first on a fresh trial), then the populated state.
  3. Open every menu, kebab (⋯) menu, and right-click menu on a drawing row and in the viewer. Screenshot each.
  4. Open every modal: upload, start review, profile wizard, share, invite, upgrade. Screenshot each step.
  5. Record the browser URL for each screen in `notes.md`. This becomes the route map.
  6. Resize the window to about 1024px wide and to a phone width (DevTools device toolbar, Ctrl+Shift+M). Screenshot the drawing list and viewer to see responsive behaviour.

**G2. Full comment/finding object and annotation operations (P0)**
- *Missing:* full `GET /api/comments/?version=` response; create, edit, delete payloads; cloud creation; reopen and dismiss; vote format conflict (P2 §2.8 vs P3 §1.1); reactions.
- *Why:* comments are the centre of the 2D loop. P3 shows only fragments.
- *Capture:*
  1. Open a reviewed drawing. Clear the network log, reload the page, and save the HAR (it captures the comment list with full objects).
  2. Click on the drawing to add a **manual pin**, type text, and save. Then drag to create a **cloud** from **bottom-right to top-left** (this tests the normaliser in P2 §4.2).
  3. Edit the pin text. Delete it.
  4. On an AI finding: thumbs-up, then thumbs-down (records the vote payload format), add an emoji reaction, **dismiss** it, then **reopen** it.
  5. Resolve one finding, then reopen it.
  6. Screenshot the pin colours for different findings, and the comment side panel in each status (open, resolved, dismissed).
  7. Zoom to 50% and 200%. Screenshot to confirm pins stay on the same features.

**G3. AI review lifecycle beyond the happy path (P0)**
- *Missing:* `running` payload, `failed` state, light depth, `enable_readout`, readout data, re-run on unchanged file (`cache_hit`), multi-page findings, review on version 2.
- *Why:* the review engine is the product's core. Error and repeat behaviour shapes the job and credit design.
- *Capture (watch credits: you have about 20):*
  1. Upload a **3-page** test PDF. Start a deep review. Record the HAR from trigger to completion so every poll is included (look for `status: running` and any progress fields).
  2. Open the run options before triggering. Screenshot all choices (depth, profile, readout toggle).
  3. If the UI offers a light review, run one and compare credits charged.
  4. Re-run the review on the **same unchanged version**. Record whether `cache_hit: true` appears and how many credits are charged.
  5. Upload a **second version** of the same drawing. Check whether old comments carry over, and whether there's a compare view. Screenshot.
  6. Hover title-block fields in the sidebar (if present). Screenshot the highlight and save the HAR containing `readout_data`.
  7. Try to trigger a failure safely: upload a PDF that is a blank page, or a non-drawing (e.g. a text document exported to PDF). Record the result and message.

**G4. Upload flows, limits, and file-type errors (P1)**
- *Missing:* when presigned vs multipart upload is used; DXF conversion; ZIP; >10-page split into a binder; oversize and wrong-type errors.
- *Why:* validation rules and error copy; binder creation logic.
- *Capture:*
  1. Upload a small PDF, a PDF of about 15 MB, and (if you have one) a PDF just over 20 MB. Save the HARs. Note which endpoint each uses (`direct-upload` vs `/api/drawings/`).
  2. Upload a DXF. Record the `pdf_status` transitions until done.
  3. Upload a DWG and a `.stl` file. Screenshot the rejection message (client-side or server response).
  4. Upload a **12-page PDF**. Record whether a binder is created, how the split is presented, and the per-sheet UI.
  5. Upload a ZIP holding two PDFs. Record the result.
  6. Screenshot upload progress, success, and failure toasts.

**G5. Review profiles: full CRUD and 3D profiles (P1)**
- *Missing:* list, edit, delete, reorder, starter vs custom, reference documents, 3D profiles (`file_kind`).
- *Capture:*
  1. Open the review-profiles screen. Screenshot it, and save a HAR of the list load.
  2. Run the drafting wizard again with different inputs (several focus areas, rules, and "don't flag" text). Screenshot each wizard step, including any follow-up questions (`asked_about`).
  3. Edit a profile, reorder two profiles, and delete one. Save the HARs.
  4. Try to attach a reference PDF to a profile. Record the upload call and any size message.
  5. Switch to the 3D model context and repeat steps 1–2 for 3D profiles.
  6. Paste more than 5000 characters into instructions. Screenshot the validation.

**G6. `@pen` lifecycle and quota (P1)**
- *Missing:* how the AI reply is fetched; 👀 reaction add and remove; behaviour when `ai_questions_remaining` reaches 0; Pen at drawing level vs thread level.
- *Capture:*
  1. Clear the log. Post `@pen <question>` as a reply. **Keep recording for 30 s without touching anything**, so the HAR shows which request delivers the AI reply.
  2. Screenshot immediately after posting (look for 👀), and again after the reply arrives.
  3. Check whether Pen can be asked outside a finding thread (a general drawing-level question). Record it if so.
  4. Note the counter value each time. If it drops on each question, record its starting point. Don't spend 20 questions just to hit zero unless the result matters to you (see G12 for limit states).

**G7. 3D: conversion, GLB structure, face picking, 3D findings (P0, resolves a key contradiction)**
- *Missing:* conversion status payloads; the GLB itself; whether faces are separate meshes or a vertex attribute; 3D comment payload; 3D finding payload with face references.
- *Why:* this decides the whole 3D pipeline design (P1 §6 vs P2 §8.3).
- *Capture:*
  1. Upload your own small STEP file (a plate with holes is fine). Record the HAR from upload until the model appears, including all status polls.
  2. Network filter "All": find the `.glb` (or similar binary) request and **save the file** (right-click the request → Open in new tab, which downloads it; the HAR "with content" also contains it). Keep it for offline inspection in a glTF viewer: count meshes and node names, and look for custom attributes such as `_FACE_ID`.
  3. Click a face and add a comment. Save the HAR with the create-comment request (look for `point`, `normal`, `face`, `camera`).
  4. Hover and click faces. Screenshot the highlight colours. Rotate so a pin is behind the part, and screenshot the occluded pin.
  5. Run a 3D AI review (10 credits for a small file). Save the **full** completed status response, including findings and how they reference faces. Screenshot the findings panel, and hover a finding to show the face highlight.
  6. Screenshot the model tree panel and the PMI panel (if present).

**G8. Autodraft: full document and own-STEP path (P1 for the A2 product line)**
- *Missing:* the complete `document` JSON (P3 §2.8 is an excerpt); the own-file path; how assumptions are edited; datum picking requests (`x-datum-*`); failure and limits.
- *Capture:*
  1. Run Autodraft on the same STEP from G7. Save the HAR from start to finish. Copy the **entire** final status response to a JSON file.
  2. Screenshot each Autodraft step: preview, faces preview, datum selection, assumptions panel, result.
  3. Change a datum assignment (click different faces for A, B, C) and regenerate. Save the HAR, and search it for `x-datum-guess` and `x-datum-faces` in both request and response headers.
  4. Edit one assumption (e.g. the thread designation). Record the request.
  5. Note the credits charged and the `model_tier` value.

**G9. Drawing editor: operations, conflicts, exports (P2)**
- *Missing:* the editor UI; `apply-ops` payloads; conflict on stale `base_version`; presence; exports.
- *Capture:*
  1. Open the generated drawing in the editor. Screenshot the full UI, every toolbar, and every panel.
  2. Perform one of each edit type (move a view, add a dimension, edit a title-block field, delete an element). Save the HAR and note the request for each.
  3. Open the **same document in two browser tabs**. Edit the same field in both within a few seconds. Record what happens: conflict message, last-write-wins, or merge. Watch `state?since=` polls for `presence` entries.
  4. Export DXF, SVG, and PDF. Save the files and the requests.

**G10. Sharing and guest access (P1)**
- *Missing:* share dialog options, link behaviour, what a guest sees and can do.
- *Capture:*
  1. Open the share dialog on a drawing. Screenshot every option. Save the HAR when you change settings.
  2. Copy the share link and open it in a **private/incognito window** (not logged in). Screenshot what the guest sees, and try to comment, resolve, run a review, and download. Save the HAR, including any 401/403 responses.
  3. Disable link sharing and reload the incognito tab. Screenshot the revoked-access state.

**G11. Binders, packages, checklists, revision compare (P2)**
- *Missing:* nearly everything beyond endpoint names.
- *Capture (for each of the four):*
  1. Open the feature's page (empty state). Screenshot.
  2. Create one item with minimal inputs. Save the HAR of the create flow.
  3. Open the item. Screenshot every tab and panel.
  4. Binders: run a light review on a sheet and export the binder report.
  5. Packages: add a STEP and a PDF, then publish. Record what "publish" changes.
  6. Checklists: create a checklist with two rules, attach it to a drawing version, and tick an item.
  7. Revision compare: with two versions of a drawing, look for a compare or diff view and screenshot it.

**G12. Credits, limits reached, and plan gating (P1)**
- *Missing:* ledger meaning (P3 §3 inconsistency); behaviour at 0 credits; which features are gated by plan; upgrade UI.
- *Capture:*
  1. Before and after **each** credit-consuming action in G3, G7, and G8, open the usage/credits page and save the HAR for `GET /api/team/ai-usage/` and `GET /api/subscription/`. Write down the action next to each ledger change.
  2. Once credits run out naturally, try to start one more review. Screenshot the blocking message, and save the HAR with the response status and body.
  3. Open the pricing/upgrade screens inside the app (**don't complete checkout**). Screenshot each step up to, but not including, payment.
  4. Note every feature that shows a lock, badge, or "upgrade" prompt on the trial.

**G13. Account settings, API keys, notifications (P2)**
- *Missing:* settings pages, API key UI, notification preferences, email content.
- *Capture:*
  1. Screenshot every tab under account and team settings.
  2. If an API key section exists, screenshot it (create a key only if you'll revoke it at once, and never record the key value).
  3. Check your email inbox after: sign-up, review completion, someone else's reply (if possible), and share. Save each email as PDF.
  4. Look for a notification bell or in-app inbox. Screenshot it and save its HAR.

**G14. Error and permission response shapes (P1)**
- *Missing:* the format of 400/401/403/404/413 responses and validation messages.
- *Capture:* these come for free from G4 (oversize/wrong type), G10 (guest denied), and G12 (no credits). Also: log out in one tab, then act in another (expect 401/403); and open a deleted drawing's URL (expect 404). Save each HAR and screenshot each message.

**G15. Non-functional observations (P3)**
- *Capture:*
  1. In each HAR from G3, G7, and G8, note the time from trigger to completion. Run each flow at least twice if credits allow.
  2. For a large PDF and a large STEP, note viewer load time (DevTools → Performance tab → record a page reload, or simply the Network "Finish" time).
  3. Note the UI language options (Settings) and the Autodraft `language` choices.

**G16. Public documentation not yet captured (P1; no login needed)**
- *Missing:* contents of help articles P1 lists but doesn't quote: sharing, team, checklists, reviews, packages, binders, drawing, Pen, text-to-drawing, 3D models, API.
- *Capture:* open each article listed in P1 §2.1 and save it as PDF (Ctrl+P). Also open the OpenAPI schema page in the browser and save it (Ctrl+S). This gives a primary source for P1 §2.9 instead of the report's transcription.

### 5.2 Gaps your trial likely cannot cover, and workarounds

| Gap | Why the trial can't cover it | Workaround |
|---|---|---|
| **Team roles and permissions matrix** (what Admin/Reviewer/Viewer can each do) | Needs several seats; inviting may need a paid plan (P1 §2.11: trial = 1 user) | Ask the vendor for a demo with a multi-user workspace; read `/en/help/team/` (G16); create a second trial with a different email and test invite acceptance if the trial allows it; otherwise design your own role matrix. |
| **SSO/SAML, EU hosting, on-prem/VPC** | Enterprise/Scale only (P1 §2.11) | Vendor sales call; security page and DPA documents. For an internal replica, these come from your own platform anyway. |
| **Paid checkout, seat changes, credit packs, cancellation, overage** | Requires payment | Screenshot up to the payment step (G12); Stripe-hosted pages are standard; ask the vendor for billing docs. Decide whether internal billing is needed at all (Q3). |
| **Large 3D reviews (up to 140 credits) and Pro-quality Autodraft (`model_tier`)** | Trial has 20 credits; `model_tier: "free"` (P3 §2.8) | Ask for extended trial credits; read `/en/help/model-ai-review/`; test with small files only. |
| **Public API v1 and batch review** | API keys may be a paid feature (not stated) | Check if the key UI exists on the trial (G13). Otherwise rely on the saved OpenAPI schema (G16). Don't test rate limits. |
| **Internal staff pages** (evals, autodraft critiques, admin user list) | Staff-only (INFERRED from P2 §1 names) | Out of scope for capture. Design your own admin and evaluation tooling. |
| **Mating checks** | May be gated or hidden (no live evidence) | Look for an entry point while logged in (G1). If absent, ask the vendor or drop it from scope. |
| **Multi-user real-time collaboration and presence with other people** | Needs a second real user | Two browsers with two trial accounts sharing a document via link, if sharing permits editing; otherwise a vendor demo. |
| **Review quality at scale** (catch rate, false positives across many drawings) | 20 credits is about 2 reviews | Don't try to measure vendor quality on the trial. Build your own evaluation set from internal drawings with known defects (see Phase 0 in Section 6). |
| **Server-side internals** (how coordinates and findings are produced, model prompts beyond profiles) | Not observable from any client | Not capturable by design. Treat it as your own engineering, de-risked by spikes. |

---

## 6. High-level build plan

No code and no technology choices. The work is ordered by dependency and risk.

### 6.1 Phases

**Phase 0: Decide and complete the data (about 2–3 weeks, in parallel with spikes)**
- *Work:* capture G0, G1, G2, G3, G7, G16 first; build an internal **evaluation set** (drawings and STEP files with known, labelled defects) to judge your own AI output.
- *Milestone:* Product B captured to at least the depth of P3; a screen inventory and route map for both products; the 3D face-identity contradiction resolved; an evaluation set with an agreed scoring method.
- *Decisions before Phase 0 ends:* the identity of Product B; v1 scope (which rows of Section 3 are in or out); whether billing or metering is needed internally; target users and deployment context.

**Phase S: Risk spikes (start now, in parallel with Phase 0)**
- S1 **2D finding localisation**: can an AI review produce findings with page + x/y positions that land on the right feature often enough? Measure against the evaluation set. *This is the riskiest part of the 2D product.* Nothing in the files describes how ClearHandoff does it (row 50).
- S2 **STEP → browser model with stable face IDs**: convert, display, click a face, and get a stable ID that the review can refer to. Include multi-part assemblies.
- S3 **3D review content**: can a geometry summary derived from STEP support useful DFM findings tied to faces?
- S4 **Autodraft feasibility**: producing a dimensioned 2D drawing from STEP is the most complex feature in the files. Decide go or no-go for v1 after the spike.
- *Milestone:* a written result per spike: works / partly / doesn't, with measured quality.
- *Decisions after spikes:* keep or cut 3D review, Autodraft, editor, and mating check from v1.

**Phase 1: Platform foundations**
- *Work:* identity integration, users, organisation/team, roles (your own matrix); a file store with documents and versions; a polymorphic "document" model (drawing, model, set, package); background-job framework with status and polling contract; audit log; usage/credit ledger (even if only for internal quotas).
- *Depends on:* Phase 0 decisions on identity, tenancy, roles, metering, and the merged data model (Section 2.4).
- *Milestone:* a user can sign in, upload a file to a folder, see versions, and see job status.
- *Decisions before:* SSO provider and account model; one or many workspaces per user; role matrix; whether "drives" and folders both exist; retention and deletion rules.

**Phase 2: 2D review workspace (no AI yet)**
- *Work:* PDF (and later DXF) viewer; % pins and revision clouds; comment threads, replies, resolve, reopen, dismiss; reactions and votes; annotated PDF export; drawing library with search and filter; trash.
- *Depends on:* Phase 1; UI capture G1 and G2.
- *Milestone:* a team can review a drawing manually end to end.
- *Decisions before:* UI design direction (copy vs redesign, see Section 7); comment statuses and permissions per role.

**Phase 3: 2D AI review**
- *Work:* review run lifecycle (pending, running, completed, failed); profiles (built-in set + custom + drafting wizard); findings materialised as comments; summary and recommendation; `@pen` follow-ups with quota; light vs deep; caching of repeat runs.
- *Depends on:* Phase 2; spike S1 passing; G3, G5, G6 captures.
- *Milestone:* review quality on the evaluation set meets the agreed bar.
- *Decisions before:* LLM provider and data-handling policy (separate track); quality bar; whether built-in profile texts are reused or rewritten (Section 7).

**Phase 4: 3D review**
- *Work:* STEP conversion jobs; 3D viewer with face picking, 3D comments, occlusion; model tree and PMI; 3D AI review and profiles; size-based limits.
- *Depends on:* Phase 1 (jobs, files); spikes S2 and S3; G7 capture. Can run **in parallel** with Phases 2–3 once Phase 1 is done.
- *Milestone:* comment on and AI-review a STEP part, with findings highlighting faces.
- *Decisions before:* supported STEP schemas and size limits; assemblies in v1 or not.

**Phase 5: Generation (Autodraft, drawing editor, text-to-drawing): only if S4 is "go"**
- *Work:* Autodraft run with assumptions and datum picking; versioned drawing-document with sync and conflict rules; editor UI; DXF/SVG/PDF export.
- *Depends on:* Phase 4 (STEP pipeline, face IDs); G8 and G9 captures.
- *Milestone:* generate, edit, and export a drawing from a STEP part.
- *Decisions before:* collaboration model (single editor vs concurrent); which drawing standards to support.

**Phase 6: Collaboration containers and sharing**
- *Work:* share links and guest access; binders (multi-sheet sets); packages; checklists; revision compare; notifications and email.
- *Depends on:* Phases 2–3; G10, G11, G13 captures.
- *Decisions before:* whether external (non-employee) guests are allowed at all; notification channels.

**Phase 7: Merge with Product B, and the admin, metering, and API layer**
- *Work:* Product B features on the shared foundation; unified navigation and settings; admin console; usage reports; quotas; optional external API.
- *Depends on:* G0; Phase 1 design must already allow for Product B. **Product B requirements must shape Phase 1, even if its features are built here.**
- *Decisions before:* everything in Section 2.4 marked ★.

**Phase 8: Hardening**
- *Work:* performance on large files, security review, access-control tests, accessibility, observability, backup and restore, and an evaluation-set regression run for every AI change.

### 6.2 Order, dependencies, and parallel tracks

```
Phase 0 (data + decisions) ──┬─────────────────────────────────────────────┐
Spikes S1–S4 ────────────────┤                                             │
                             v                                             │
                     Phase 1 Foundations ───────────────┐                  │
                       │                                │                  │
                       v                                v                  v
             Phase 2 2D workspace              Phase 4 3D review     (G0 → Product B design
                       │                                │              feeds Phase 1 + 7)
                       v                                v
             Phase 3 2D AI review              Phase 5 Generation (if S4 go)
                       │                                │
                       └──────────────┬─────────────────┘
                                      v
                       Phase 6 Collaboration containers
                                      v
                       Phase 7 Merge B + admin/metering/API
                                      v
                       Phase 8 Hardening (continuous from Phase 3)
```

**Can run in parallel:**
- Phase 0 captures ‖ spikes S1–S4.
- After Phase 1: 2D track (Phases 2→3) ‖ 3D track (Phase 4 → 5).
- UI design work ‖ Phase 1 backend foundations.
- Evaluation-set building ‖ everything (one domain expert).

**Riskiest parts, to de-risk first (in order):**
1. **Product B unknown.** It could force a different tenancy or data model (G0).
2. **2D finding localisation and review quality** (S1). This is the core value, and the files contain no observed mechanism.
3. **Stable 3D face identity across conversion and revisions** (S2). The files contradict each other here.
4. **Autodraft quality** (S4). High complexity; may not be worth v1.
5. **Concurrent editing in the drawing editor.** The conflict behaviour hasn't been captured (row 85).

---

## 7. Items needing a separate decision

Flagged only. They don't change the feasibility assessment above.

1. **Brand names and identity:** "ClearHandoff", "Pen"/`@pen`, and any logos, colours, or UI look. Decide whether the replica uses its own names and visual design.
2. **Verbatim review-profile prompts:** P1 §2.6–2.7 and P2 §3 reproduce 17 prompt texts from the vendor's docs and bundle. Decide whether these may be reused, adapted, or must be written from scratch.
3. **Copied code and algorithms:** P1 §3 and P2 §4–5 present snippets described as recovered from production bundles (e.g. the cloud path). Decide whether recovered code may be used, or only re-implemented from a neutral spec.
4. **How the data was collected:** the reports describe bundle decompilation, scripted browser handshakes, and command-line probes (P1 §10.1, P2 Executive Summary). Check the vendor's terms of service for both products, especially trial terms, before further collection, including the manual capture in Section 5.
5. **Credentials and personal data inside the reports:** P3 §2.1 contains a `sessionid` cookie value and a CSRF token; P3 also contains a personal email address and name. Decide on redaction, and log that session out so the token is invalidated.
6. **Report provenance:** the reports were written by a different user and path (`C:\Users\Vignesh.M\...`). Confirm ownership and permission to use them.
7. **Vendor example files:** Autodraft examples (P3 §1.2) are vendor assets. Decide whether outputs derived from them can be kept as reference material.
8. **Company data in third-party tools:** uploading internal drawings to the live products during capture, and later to any LLM provider in the replica (export control, confidentiality).

---

## 8. Questions for me

Only questions whose answers change the plan:

1. **What is the second product?** None of the three files covers it. If you meant ClearHandoff's 2D vs 3D lines, say so, and Gap G0 goes away.
2. **Is v1 scope workflow parity or AI-quality parity?** Workflow parity can start now. Quality parity needs the evaluation set and spikes first, and changes the timeline.
3. **Do you need billing, credits, or quotas internally?** If not, roughly a tenth of the inventory (plans, Stripe, packs, seats) drops out, and the credit ledger becomes a simple usage report.
4. **Are Autodraft, the drawing editor, and mating checks in scope for v1?** They're the most complex and least evidenced parts. Cutting them removes Phase 5 and spike S4.
5. **Will external parties (suppliers, guests) use the replica?** This decides whether sharing, guest access, and packages/RFQ are needed, and shapes the identity model.
6. **Can you get a second account or a vendor demo?** Without one, roles, permissions, and multi-user behaviour must be designed rather than copied.
