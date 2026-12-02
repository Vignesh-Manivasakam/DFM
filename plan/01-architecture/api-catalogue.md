# API catalogue

Every endpoint the stories may use. **Stories must not add endpoints that aren't listed here.** If one is needed, log an open question first.
Basis: **O** = path observed (source); **I** = inferred (reason); **A** = our design.
Conventions (DR-17): JSON, trailing slash, session cookie + `X-CSRFToken` header on unsafe methods, errors `{"detail": "..."}` (+ optional `"code"`), pagination `{count, next, previous, results}` (O: EV drawings list). Another team's object → 404. Wrong role → 403.

## Platform
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| GET | `/api/health/` | `{"status":"ok","db":true}` | A | US-001 |
| GET | `/api/auth/csrf/` | sets the `csrftoken` cookie, returns 204 | A (needed for an SPA) | US-010 |
| POST | `/api/auth/login/` | `{email, password}` → user | O path (P2 §2.1) | US-010 |
| POST | `/api/auth/logout/` | 204 | O path (P2 §2.1) | US-010 |
| GET | `/api/auth/me/` | current user | O (EV query `me`, perf entries) | US-010 |
| PATCH | `/api/auth/profile/` | `{first_name, last_name, language, email_on_new_review}` | O path (P2 §2.1); fields O from user payload | US-013 |
| GET | `/api/auth/sso/login/`, `/api/auth/sso/callback/` | OIDC redirect flow | A | US-014 |

## Teams, drives, folders
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| GET | `/api/team/` | team, members, invites, seats, `current_user_role`, `can_manage_team`, `can_leave_team`, `cannot_leave_reason` | O (EV `authenticated_team_state.json`) | US-021 |
| PATCH | `/api/team/` | `{name}` | A | US-022 |
| POST | `/api/team/members/` | `{email, role}` add an existing or new internal user | I (P2 §2.13 alias `/api/teams/members/`); behaviour A | US-023 |
| PATCH | `/api/team/members/{id}/role/` | `{role}` | O path (P2 §2.13) | US-022 |
| DELETE | `/api/team/members/{id}/` | remove member | O path (P2 §2.13) | US-022 |
| POST | `/api/team/leave/` | leave team | O path (P2 §2.13) | US-024 |
| GET | `/api/drives/` | team + personal drives | O (EV) | US-020 |
| GET | `/api/folders/?drive={id}&parent={id\|root}` | child folders | O path (EV perf); params A | US-033 |
| POST | `/api/folders/` | `{name, drive_id, parent_id}` | A | US-033 |
| GET/PATCH/DELETE | `/api/folders/{id}/` | detail with `path` (breadcrumbs) / rename / delete empty folder | A | US-033 |

## Files and versions
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| GET | `/api/files/?drive=&folder=&search=&kind=&status=&sort=last_updated&page=1` | file list (paginated) | O path + `sort`, `page` (EV); `search`, `status`, `folder`, `drive` (P2 §2.2); `kind` A | US-032 |
| POST | `/api/files/` | multipart `name, file, drive_id?, folder_id?` → 201 file | O (P3 §2.1) | US-030 |
| GET | `/api/files/{id}/` | file with `versions[]`, `latest_version`, `location` | O (EV drawing detail) | US-030 |
| PATCH | `/api/files/{id}/` | `{name?, folder_id?}` | O rename (P1 §2.9 #4); move A | US-035 |
| DELETE | `/api/files/{id}/` | move to trash (204) | I (P2 §2.2 trash exists) | US-035 |
| GET | `/api/files/trash/` | trashed files | O path (P2 §2.2) | US-035 |
| POST | `/api/files/restore/` | `{ids:[...]}` | O (P2 §2.2) | US-035 |
| POST | `/api/files/purge/` | `{ids:[...]}` | O (P2 §2.2) | US-035 |
| POST | `/api/files/{id}/revisions/` | multipart `file`, optional `resolved_comment_ids[]` → new version + comment carry-over | O path (P2 §2.2) + US-058 | US-036, US-058 |
| POST | `/api/versions/{id}/triage/` | `{resolved_comment_ids[]}` resolve carried comments on prior version | A | US-058 |
| POST | `/api/files/{id}/access/` | `{email, role: "commenter"\|"editor"}` grant personal-drive teammate access | A (`D-30`) | US-120 |
| DELETE | `/api/files/{id}/access/{access_id}/` | revoke personal-drive teammate access | A (`D-30`) | US-120 |
| GET | `/api/files/shared-with-me/` | paginated files shared with current user | O path | US-120 |
| GET/POST | `/api/packages/` | list packages / create package (`{name, file_ids[], drive_id, folder_id?}`) | O list fields (EV) / A create | US-122 |
| GET/PATCH | `/api/packages/{id}/` | package detail (`stale_model_warning`) / update items or bump revision | A | US-122 |
| GET | `/api/sheet-sets/`, `/api/sheet-sets/{id}/`, `/api/sheet-sets/{id}/export/` | multi-sheet set list, detail (`approved_sheets`), combined PDF export | O prefix (P2 §2.9) / A internal routes & shapes | US-123 |
| POST | `/api/files/bulk-upload/` | multipart zip | O path (P2 §2.2) | US-039 (BD) |
| GET | `/api/versions/{id}/file/` | viewable PDF (original or converted from DXF) | A (replaces signed S3 URLs, DR-07) | US-038 |
| GET | `/api/versions/{id}/original/` | original upload (PDF/DXF/STEP) | I (P1 §2.9 #8–9) | US-038 |
| GET | `/api/versions/{id}/annotated-pdf/?status=open` | PDF with numbered pins + comment table (`status=open` default excludes resolved/dismissed; `status=all` includes all) | I (P1 §2.9 #10, per drawing there) | US-059 |
| GET | `/api/versions/{id}/glb/` | web mesh | A | US-101 |
| GET | `/api/versions/{id}/faces/` | face map JSON | A (DR-10) | US-101 |
| GET | `/api/versions/{id}/model-info/` | model info JSON; `?include=summary` adds the AI geometry summary | O (P3 §2.6); param A | US-101, US-102, US-104 |

## Comments
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| GET | `/api/comments/?version={id}` | comments with nested `replies[]` and reactions | O (EV comment list) | US-050 |
| POST | `/api/comments/` | `{version, page, x_percent, y_percent, shape, width_percent?, height_percent?, text}` or `{version, anchor: {target, extra_faces?, hit_point, hit_normal, view?}, text}` for 3D | O fields (P2 §2.8, P1 §2.9); `anchor` A | US-051, US-052, US-112 |
| PATCH | `/api/comments/{id}/` | `{text?, x_percent?, y_percent?}` | O (P2 §2.8) + Study Delta pin drag | US-051, US-056 |
| DELETE | `/api/comments/{id}/` | 204 | O (P2 §2.8) | US-056 |
| POST | `/api/comments/{id}/resolve/` | → `status: resolved` | O (P3 §2.5) | US-055 |
| POST | `/api/comments/{id}/reopen/` | → `status: open` | O (P2 §2.8) | US-055 |
| POST | `/api/comments/{id}/dismiss/` | AI only → `status: dismissed`, `ai_dismissed: true` | O (P2 §2.8) | US-074 |
| POST | `/api/comments/{id}/feedback/` | `{feedback: "up"\|"down"\|null}` | O path; body I (stored field `user_feedback`, EV; P2 and P3 disagree on body) | US-074 |
| POST | `/api/comments/{id}/reply/` | `{text}` → reply (+ `@ai` assistant trigger) | O (P3 §2.4) | US-054, US-076 |
| PATCH/DELETE | `/api/replies/{id}/` | edit / delete own reply | A | US-056 |
| POST | `/api/comments/{id}/react/` | `{emoji}` toggles the user's reaction | O path (P2 §2.8) | US-057 |
| POST | `/api/replies/{id}/react/` | `{emoji}` | I (E §1.3, no raw evidence) | US-057 |

## AI runs, usage
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| POST | `/api/versions/{id}/ai-runs/` | `{review_profile_id?, custom_instructions?, review_mode?: "quick"\|"thorough", extract_title_block?}` → 201 run | O (P3 §2.3; P2 §2.3); `review_mode` A | US-060, US-073, US-043, US-077 |
| GET | `/api/ai-runs/{id}/` | run with `status`, `results`, `usage_units` | O (P3 §2.3) | US-060 |
| GET | `/api/team/usage/` | `{events[], usage_summary}` | O (P3 §3, EV) | US-061 |
| GET/PUT | `/api/team/quota/` | `{monthly_limit_units}` per period | A | US-062 |

## Reviews, checklists
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| GET | `/api/reviews/?version={id}` | review decisions | O (EV query `reviews`) | US-072, US-090 |
| POST | `/api/reviews/` | `{version, decision, comment}` | I (decision object shape, EV) | US-090 |
| GET/POST | `/api/reviews/requests/` | `?version={id}` or `?assigned_to=me&status=pending` / `{version, reviewer_ids[], checklist_id?}` | O GET (`[]`, EV) / A POST | US-091 |
| POST | `/api/reviews/requests/{id}/cancel/` | mark request `cancelled` | A | US-091 |
| GET/POST | `/api/checklists/?file_kind=` | templates | O (P2 §2.11, EV) | US-092 |
| PUT/DELETE | `/api/checklists/{id}/` | update / delete | O (P2 §2.11) | US-092 |
| GET/PUT/DELETE | `/api/versions/{id}/checklist/` | attached checklist `{checklist_id}` | O (P2 §2.11) | US-093 |
| POST | `/api/versions/{id}/checklist-items/` | `{item_id, state: "checked"\|"unchecked"\|"not_applicable"}` | O (P2 §2.11) + Study Delta tri-state | US-093 |

## Profiles, references
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| GET | `/api/review-profiles/` | `{review_profiles[], max_length:5000, max_profiles:100, feature_available}` | O (EV) | US-080 |
| POST | `/api/review-profiles/` | create | I (E §4.2; standard REST) | US-080 |
| PATCH/DELETE | `/api/review-profiles/{id}/` | update / delete | I | US-080 |
| POST | `/api/review-profiles/reorder/` | `{ids:[...]}` | A (field `position` O) | US-081 |
| GET | `/api/review-profiles/wizard/` | wizard options (focus keys); we return only `options` | O (EV `authenticated_review_onboarding.json`) | US-083 |
| POST | `/api/review-profiles/wizard/draft/` | `{focus[], focus_text, rules, dont_flag, file_kind}` → 202 `{run_id}`; draft arrives in the run's `results` (vendor answers synchronously; we use a job per architecture rule 2) | O path (P3 §2.2); async A | US-083 |
| POST | `/api/review-profiles/wizard/commit/` | `{name, instructions, file_kind}` → profile | O (P3 §2.2) | US-083 |
| GET/POST | `/api/reference-documents/` | list / upload PDF (≤50 MB) | O path (EV settings network), limit O (screen text) | US-084 |
| DELETE | `/api/reference-documents/{id}/` | delete | A | US-084 |
| GET | `/api/review-profiles/library/?file_kind=` | starter profile library list | A (D-32) | US-082 |
| POST | `/api/review-profiles/library/{library_key}/copy/` | copy starter profile to team | A (D-32) | US-082 |

## Provisional (Gated by US-145 / D-31)
| Method | Path | Purpose | Basis | Story |
|---|---|---|---|---|
| POST | `/api/step-generation/*` | generate Autodraft drawing from STEP | O path prefix (P2 §2.6) | US-160 |
| POST | `/api/drawing-documents/{id}/sync/` | versioned change sync | O (P3 §2.7) | US-161 |
| GET | `/api/drawing-documents/{id}/state/?since=` | versioned state & presence poll | O (P3 §2.7) | US-161 |
| GET | `/api/drawing-documents/{id}/export-dxf/` *(also `export-svg/`, `export-pdf/`)* | export generated document | O paths (P2 §2.5) | US-163 |

## Not in v1 (paths observed, no story builds them)
Public `/api/v1/*` with API keys; `/api/api-keys/`; `/api/subscription/*` (Stripe); `/api/mating-checks/*`; `/api/autodraft-profiles/`; `/api/upload-requests/`; `/api/analytics/pageview/`; internal eval endpoints.
