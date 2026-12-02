# Data model

Legend: **O** = OBSERVED (field seen in captured payloads; source given), **I** = INFERRED (reason given), **A** = ASSUMED (our design, no evidence).
Main sources: P3 §2 (live payloads), EV = `evidence/authenticated_*.json` and `authenticated_query_cache_dump.json`, E = `docs/EMPIRICAL_GAP_REMEDIATION_REPORT.md` (used only where backed by EV).
All primary keys are UUIDs (O: every captured id is a UUID) except `User.id`, which is an integer (O: `"id": 6173`, EV). Timestamps are UTC ISO-8601 (O).

## 1. Entity overview

```
Team 1─* Membership *─1 User
Team 1─* Drive (kind: team | personal)       User 1─1 personal Drive
Drive 1─* Folder (tree via parent)
Drive/Folder 1─* ReviewFile (kind: drawing | model)
ReviewFile 1─* Version 1─* Comment 1─* Reply
                     │        └─* Reaction (on comment or reply)
                     ├─* AIRun ──* Comment(source=ai)
                     ├─* ReviewDecision
                     ├─* ReviewRequest   (blocked)
                     └─0..1 VersionChecklist ─* ChecklistItemState
Team 1─* ReviewProfile *─* ReferenceDocument
Team 1─* Checklist 1─* ChecklistItem
Team 1─* UsageEvent        Team 1─1 Quota (A)
```

## 2. Entities

### User (`accounts`)
| Field | Type | Basis |
|---|---|---|
| id | int | O (EV `created_by.id: 6173`) |
| email (unique, also username) | str | O (`username` = email, EV) |
| first_name, last_name | str | O |
| language | str, default `en` | O |
| role | derived from Membership, exposed on `/api/auth/me/` | O (`"role": "admin"` on user payload, EV) |
| email_on_new_review | bool, default true | O |
| avatar | str (URL or empty) | O |
| onboarding_completed | bool | O |
| has_usable_password, sso_linked | bool | O (`has_usable_password`, `google_linked`, EV); we use `sso_linked` instead of `google_linked` (A, org SSO) |
| is_superuser | bool | O |
Excluded: `phone`, `marketing_opt_in`, `is_impersonating`, `organization` free-text (O but not needed internally; A).

### Team (`teams`)
| Field | Type | Basis |
|---|---|---|
| id | uuid | O |
| name | str | O |
| created_at, updated_at | datetime | O |
| member_count | computed | O |
| plan | str, fixed `internal` | I (O field `plan: "free"`; billing out of scope, DR-18) |
Excluded: country, VAT, billing address fields (O in EV team state, but billing is out of scope).
Constraint: one team per user in v1 (I: `user.team` is a single object, EV; A for the merged app, OQ-06).

### Membership
| Field | Type | Basis |
|---|---|---|
| id | uuid | O (EV members[].id) |
| team, user | FK | O |
| role | enum `admin` \| `member` \| `billing_admin` | O (team page text: ADMIN, MEMBER, BILLING ADMIN with permissions, EV `authenticated_settings_all_tabs.json`) |
| created_at | datetime | O |
| can_manage_team, can_manage_billing, can_work_on_files | computed from role | O (field names EV; mapping from team page text) |
Rules (O, team page): admin = manage team + billing + work on files; member = work on files only; billing_admin = billing only, **cannot work on files**. A team must keep at least one admin (I from `cannot_leave_reason: "SOLO_USER"`).

### Invite (A for the internal version)
`id, team, email, role, created_by, created_at, accepted_at`. Basis: O `invites: []` and `seats.pending` exist (EV); the fields are A.

### Drive
| Field | Type | Basis |
|---|---|---|
| id | uuid | O |
| kind | `team` \| `personal` | O (EV `/api/drives/`) |
| name | str (team name, or "My drive") | O |
| team | FK | I |
| owner | FK User, personal drives only | I |
| role (per requesting user), member_count, external, externals | computed | O (fields seen); `external`/`externals` not used in v1 (A) |

### Folder
`id, drive, parent (nullable), name, created_by, created_at`. Basis: O `folder_id`, `folder_name`, `/api/folders/` query keys (`children`, `detail`, `access`); tree shape I; fields A.

### ReviewFile (the "file" record; `files`)
| Field | Type | Basis |
|---|---|---|
| id | uuid | O |
| name | str | O |
| kind | `drawing` \| `model` | O `kind: "drawing"` (P3 §2.1, EV); `model` I (3D upload in a package, E §1.4, `step_file`/`glb_file` on version) |
| drive, folder (nullable) | FK | O (`location.drive`, `folder_id`, EV) |
| created_by | FK User | O |
| created_at, updated_at | datetime | O |
| share_token | uuid | O (sharing itself is blocked, EPIC-13) |
| link_sharing_enabled | bool, default false | O |
| deleted_at | datetime null (trash) | I (P2 §2.2 trash/restore endpoints) |
| package (nullable) | FK ReleasePackage | O field `package_id` (EV); US-122 |
| sheet_set (nullable), sheet_number | FK SheetSet, int nullable | US-123 |
Excluded in v1: `slug`, `from_upload_request_*`, `submitted_by`, `model_review_quotes`, `is_example`, `source_document_id`, `has_staged` (O, but their features are out of v1 or blocked).

### Version
| Field | Type | Basis |
|---|---|---|
| id | uuid | O |
| review_file | FK | O |
| version_number | int, unique per file, starts at 1 | O |
| file | original PDF (or PDF converted from DXF) | O |
| dxf_file, step_file, glb_file | file, nullable | O (EV) |
| pdf_status, glb_status | null \| pending \| running \| completed \| failed | O fields (EV); values I from job status enum |
| pdf_error, glb_error | str, default "" (+ nullable `glb_error_code`: `unreadable_file` \| `external_references` \| `too_complex` \| `conversion_timeout`) | O / A |
| page_count | int | O |
| uploaded_by, uploaded_at | | O |
| review_status, reviewed_by, reviewed_at | nullable | O (EV); set from latest human ReviewDecision (I) |
| comment_count, open_comment_count | computed | O |
| has_successful_ai_review | computed | O |
| model_info | JSONB, nullable (models only) | O shape (P3 §2.6) |
| faces_file | file, nullable (models only) | A (DR-10 option B) |

### Comment (`comments`)
| Field | Type | Basis |
|---|---|---|
| id | uuid | O |
| file_version | FK Version | O |
| page | int ≥1 (null for 3D) | O |
| x_percent, y_percent | decimal 0–100 (null for 3D) | O |
| shape | `pin` \| `cloud` | O |
| width_percent, height_percent | decimal, nullable (cloud only) | O |
| anchor | JSONB, nullable — 3D: `{target:{part_index, face_index}, extra_faces:[{part_index, face_index}], hit_point:[x,y,z], hit_normal:[nx,ny,nz], view:{eye, look_at}\|null}` | O field exists (null in 2D, EV); schema A (US-112, US-103) |
| text | str | O |
| status | `open` \| `resolved` \| `dismissed` | O enum (P1 §2.9); `open`/`resolved` seen live (EV) |
| source | `user` \| `ai` | O (P1 §2.9; EV `source: "ai"`) |
| ai_confidence | `High` \| `Medium` \| `Low`, nullable | O |
| ai_suggested_fix | str, nullable | O |
| ai_dismissed | bool | O |
| ai_review_run | FK AIRun, nullable | O |
| ai_review_profile_name | str snapshot | O |
| model_label | str, nullable | O (an observed model/version label field; we store our own model label, A) |
| from_analyzers | JSON list | O (P3 §2.3 finding) |
| user_feedback | `up` \| `down` \| null | O (EV `user_feedback: "up"`) |
| reference_citation | JSON, nullable | O field (null, EV); shape unknown (blocked US-085) |
| checklist_item | str, default "" | O field; link meaning unknown |
| carried_from, carried_from_version, resolved_in_version_number, is_unpinned | nullable | O fields (EV); behaviour blocked (US-058) |
| created_by (null for AI), created_at, updated_at | | O |
Constraints: `x_percent`, `y_percent` within [0,100]; cloud needs width/height > 0 and box within the page (A: clamp to page).

### Reply
`id, comment, text, source (human|ai), created_by (null for AI), created_at, reference_citation (null)`. Basis: O (EV reply objects; `source: "human"` on replies vs `"user"` on comments: keep the observed values).

### Reaction
`id, target (comment or reply), emoji, user (nullable), is_ai (bool)`. API output per target: `reactions: {emoji: count}`, `user_reactions: [emoji]`, `reaction_users: {emoji: [names|"AI"]}`. Basis: O output shape (EV); table design A. Allowed emoji set: A (OQ-11).

### AIRun (`ai`)
| Field | Type | Basis |
|---|---|---|
| id | uuid | O |
| file_version | FK; nullable only for `kind=profile_draft` (US-083) | O / A |
| kind | `drawing_review` \| `model_review` \| `assistant_reply` \| `profile_draft` | A (needed for the shared run table) |
| status | pending \| running \| completed \| failed | O |
| review_profile | FK nullable; `review_profile_name`, `custom_instructions` snapshots | O |
| review_mode | `thorough` (default) \| `quick` | A (internal rename; `quick` specified in US-077) |
| reference_document_names | JSON list | O |
| prior_ai_findings_in_context | bool | O field (EV); meaning I: earlier AI findings were given to the model |
| results | JSONB `{summary, recommendation, findings[]}` | O (P3 §2.3) |
| ai_model, model_label | str | O (`ai_model` and an observed model/version label field; values ours, A) |
| cache_hit | bool | O field; caching blocked (A: always false in v1) |
| started_at, completed_at, created_at | | O |
| created_by | FK User | A |
| error | str | A |
| tokens_in, tokens_out, duration_ms | int | A (cost tracking) |
| usage_units | int | O |

Finding (inside `results.findings[]`): `page, issue, x_percent, y_percent, comment_id, confidence (High|Medium|Low), suggested_fix, from_analyzers[], citation?` (O P3 §2.3; optional `citation` US-085). Optional `results.title_block[]` (`{key, label, value, page, bbox_percent}`, US-043). For 3D: `{issue, suggested_fix, confidence, check_type, measured_mm?, threshold_mm?, face_ids[]}` (`US-103`).
`recommendation`: `approve` \| `request_changes` (O P3 §2.3, §2.6); `comment` A as fallback.

### ReviewDecision (`reviews`)
`id, file_version, decision (approve|request_changes|comment), comment (text), is_ai, ai_recommendation, ai_review_run, created_by, created_at, replies, reactions`. Basis: O (EV `reviews` query: `decision: "comment"`, `is_ai: true`, `ai_recommendation: "request_changes"`). `approve` and `request_changes` as human decisions: I from `ai_recommendation` values and `review_status` on Version.

### ReviewRequest (`reviews`, US-091)
`id, file_version (FK Version), requested_by (FK User), reviewer (FK User), checklist (FK Checklist, nullable), status (pending|completed|cancelled), created_at, completed_at (nullable)`. Unique active `(file_version, reviewer)` for `pending` requests. Basis: O `GET /api/reviews/requests/?version=`; fields A.

### ReviewProfile (`profiles`)
| Field | Basis |
|---|---|
| id, team, name, instructions (≤5000 chars) | O (`max_length: 5000`) |
| file_kind `drawing` \| `cad` | O (EV profile list; E §G5) |
| is_starter, library_key, position | O |
| reference_documents (M2M) | O `reference_document_ids` |
| created_by, updated_by, created_at, updated_at | O |
Constraint: max 100 profiles per team (O `max_profiles: 100`).

### ReferenceDocument & ReferenceChunk (`profiles`, US-084, US-085)
`ReferenceDocument(id, team, name, file (PDF ≤50 MB), uploaded_by, created_at, page_count, index_status: pending|running|completed|failed)`. `ReferenceChunk(id, document, page, chunk_index, content, embedding vector/JSONB)` (pgvector per `D-29`). Basis: O endpoint `/api/reference-documents/` and the 50 MB limit on screen (EV settings tabs); chunk schema A (`D-29`). The "max 200 files" claim (E §1.2) has no raw evidence: treat it as A.

### Sharing & Containers (`files`, US-120, US-122, US-123)
- `FileAccess(id, file FK ReviewFile, user FK User, role: commenter|editor, granted_by, created_at)`, unique `(file, user)` (same-team only per `D-30`).
- `ReleasePackage(id, team, drive, folder nullable, name, revision_number, created_by, created_at, updated_at)` and `PackageItem(id, package, file FK ReviewFile, role: primary_model|drawing|supporting, pinned_model_version_id nullable, position)`.
- `SheetSet(id, team, drive, folder nullable, name, original_file, created_by, created_at)` linking single-page `ReviewFile(sheet_set, sheet_number)` sheets when uploaded PDFs exceed `SHEET_SET_PAGE_THRESHOLD` (`10`, starting value chosen by us, tunable).

### Checklist, ChecklistItem, VersionChecklist, ChecklistItemState
O: settings page text ("Lists your reviewers tick off on a version. Pick one when you ask for a review.", tabs Drawings / 3D CAD), endpoints `/api/checklists/`, `/api/versions/{id}/checklist/`, `/ticks/` (P2 §2.11, EV). Fields A: `Checklist(id, team, name, file_kind, items)`, `ChecklistItem(id, checklist, text, position)`, `ChecklistItemState(version, item, state: checked|unchecked|not_applicable, user, at)`.

### UsageEvent (`usage`)
| Field | Basis |
|---|---|
| id, team, type (`usage` \| `reset`), date | O (P3 §3, EV) |
| user, file name snapshot, version_number | O (`user_name`, `file_name`, `version_number`) |
| units | O |
| period_usage | O (meaning partly unclear; we store the running total for the period, I) |
| run (FK AIRun) | A |

### Quota (A, OQ-05)
`team, period_start, period_end, monthly_limit_units (nullable = unlimited)`. Mirrors O `credits_summary` fields (`credits_included`, `credits_used`, `credits_remaining`, `current_period_start/end`).

## 3. Out of v1 (entities seen but not modelled)
SheetSetRevision (automatic sheet re-matching), UploadRequest, DrawingDocument (gated by `US-145` / `D-31`), AutodraftProfile, MatingCheck, ApiKey, Subscription/Stripe objects. See `plan/00-overview/scope-and-goals.md`.
