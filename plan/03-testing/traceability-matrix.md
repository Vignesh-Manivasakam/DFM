# Traceability matrix

Two parts:
1. **Requirement → story.** Every row of the Phase 1 feature inventory (`docs/replica-plan.md` §3, rows 1–106), plus items found later in `evidence/`, maps to a story or is out of scope with a reason.
2. **Story → test cases.** Agents update the "Result" column when a story is DONE (`pass <date>`).

## 1. Requirement → story

| Inv. row | Requirement | Story / decision | Note |
|---|---|---|---|
| 1 | Session cookie + CSRF auth | US-010, US-011 | |
| 2 | Email/password login | US-010 | local accounts for dev; SSO later |
| 3 | Email-exists check | Out of scope | no self sign-up internally |
| 4 | Registration | Out of scope | users come from SSO or admin (US-023, US-130) |
| 5 | Google sign-in | Out of scope | replaced by org SSO (US-014) |
| 6 | Profile edit, avatar | US-013 | avatar upload out of v1 |
| 7 | Countries / VAT | Out of scope | billing (DR-18) |
| 8 | Logout | US-010, US-012 | |
| 9 | SSO/SAML | US-014 (R, D-24) | |
| 10 | API keys | Out of scope | no public API in v1 |
| 11 | Team members, invites, roles, remove, leave | US-020–US-024 | roles corrected to admin/member/billing_admin (EV) |
| 12 | Team AI-usage ledger | US-061, US-063 | |
| 13 | Seat management | US-021 (read-only `seats`) | seat purchase out (billing) |
| 14 | Library list, search, filters, paging | US-032 | |
| 15 | Folders and drives | US-020, US-033, US-034 | |
| 16 | PDF upload | US-030, US-031 | |
| 17 | Presigned direct upload | Out of scope | single PC, LAN upload (DR-07) |
| 18 | DXF upload + conversion | US-037 | |
| 19 | ZIP upload | US-039 (BD, G4) | |
| 20 | File size limits | US-030, US-031, US-037, US-084, US-100, US-103 | settings (OQ-15) |
| 21 | Unsupported formats rejected | US-031, US-030 | |
| 22 | New version upload | US-036 | |
| 23 | Version payload | US-030 | |
| 24 | Rename / delete | US-035 | |
| 25 | Trash, restore, permanent delete | US-035 | |
| 26 | Download original | US-038 | |
| 27 | Annotated PDF export | US-059 | |
| 28 | Revision comparison | US-124 (BD, G3) | |
| 29 | Approvals / sign-off | US-090, US-072 | |
| 30 | PDF render with layers | US-040 | text layer deferred |
| 31 | Percent pins | US-042, US-051 | |
| 32 | Revision clouds | US-052 | |
| 33 | Pin colours by category | US-042 (colour by source/status) | category colours out: no `type` field in live data |
| 34 | Title-block readout | US-043 (BD, G3) | |
| 35 | Zoom / pan | US-040 | |
| 36 | Trigger review with profile | US-060, US-073, US-086 | |
| 37 | Depth light/deep; readout flag | US-077 (BD), US-043 (BD) | |
| 38 | Status polling | US-060, US-073 | |
| 39 | failed/running states | US-060, US-075 | |
| 40 | Finding payload | US-071 | |
| 41 | Summary + recommendation | US-071, US-072 | |
| 42 | Findings materialised as comments | US-072 | |
| 43 | Review cache (`cache_hit`) | Out of v1 | field returned as false; revisit after G3 |
| 44 | Built-in profiles | US-082 (R, D-32) | |
| 45 | Profile drafting wizard | US-083 | |
| 46 | Profile CRUD, reorder | US-080, US-081 | |
| 47 | Reference documents | US-084, US-085 (BD) | |
| 48 | Custom instructions per run | US-060, US-073 | |
| 49 | Batch review | Out of scope | public API only |
| 50 | Server-side coordinate generation | US-071, US-141 | our method, measured by spike |
| 51 | List comments | US-050 | |
| 52 | Create pin / cloud | US-051, US-052 | |
| 53 | Edit / delete comment | US-056 | |
| 54 | Reply | US-054 | |
| 55 | `@pen` assistant | US-076 | handle `@ai` (OQ-13) |
| 56 | 👀 reaction while answering | US-076, US-057 | |
| 57 | Resolve | US-055 | |
| 58 | Reopen; dismiss | US-055, US-074 | |
| 59 | Thumbs vote | US-074 | |
| 60 | Emoji reactions | US-057 | |
| 61 | Ask via public API | Out of scope | public API |
| 62 | How AI reply reaches client | US-076 | polling |
| 63 | STEP upload + GLB | US-100, US-101 | |
| 64 | model-info | US-101, US-104 | |
| 65 | 3D viewer | US-110 | |
| 66 | Face click → comment | US-111, US-112 | |
| 67 | Pin occlusion fade | US-113 | |
| 68 | Face identity mechanism | US-101, US-142 | DR-10 provisional |
| 69 | 3D AI review | US-103 (BD, G7), US-143 | |
| 70 | 3D finding payload | US-103, US-114 (BD, G7) | |
| 71 | 3D credits by size | US-103 | |
| 72 | Replace model file | US-036 (new version) | separate replace action out |
| 73 | Assembly tree | US-101, US-104 | |
| 74 | Mating check | Out of scope | no live evidence (scope §5) |
| 75 | PMI display | Out of v1 | US-104 shows "No PMI" |
| 76–88 | Autodraft, datums, assumptions, drafts, sync, presence, editor, exports | US-145, US-160–US-163 (R, D-31) | |
| 89 | Text-to-drawing | Out of scope | no evidence |
| 90 | JSON-to-drawing | Out of scope | no evidence |
| 91 | Share link / guests | US-120 (BD), US-121 (Out of scope, D-30) | |
| 92 | Binders | US-123 (BD) | |
| 93 | Packages | US-122 (BD) | |
| 94 | Checklists | US-092, US-093 | |
| 95 | Notifications | US-094 (BD, G13) | |
| 96 | Plans | Out of scope | billing |
| 97 | Credit costs per action | US-060, US-061, US-103 | recorded, not billed |
| 98 | Stripe checkout etc. | Out of scope | billing |
| 99 | Billing settings | Out of scope | billing |
| 100 | Behaviour at 0 credits | US-062 (R, D-27) | |
| 101 | Public REST API v1 | Out of scope | no internal consumer |
| 102 | Webhooks | Out of scope | vendor has none either |
| 103 | CAD/PLM integrations | Out of scope | vendor waitlist only |
| 104 | Internal staff tools | US-130, US-140 (our own) | |
| 105 | Hosting, retention, no-training policy | US-131, US-132; OQ-04, OQ-14 | |
| 106 | Navigation shell, dashboard, empty states | US-012, US-032 (+ empty states in every UI story) | onboarding tour out |
| E-1 | Human/AI review decisions object | US-072, US-090 | found in EV after Phase 1 |
| E-2 | Review requests | US-091 (BD, G11) | |
| E-3 | Comment carry-over fields | US-058 (BD, G3) | |
| E-4 | Upload requests (`/api/upload-requests/`) | Out of v1 | purpose unknown; no evidence beyond an empty list |
| E-5 | Autodraft profiles settings | EPIC-16 (R, D-31) | |
| E-6 | Settings routes and navigation | US-013 | |

## 2. Story → test cases

Result: `—` = not run yet. Set to `pass YYYY-MM-DD` when the story is DONE.

| Story | Status | Test cases | Result |
|---|---|---|---|
| US-001 | DONE | TC-001-01..06 | pass 2026-11-07 |
| US-002 | DONE | TC-002-01..04 | pass 2026-11-07 |
| US-003 | DONE | TC-003-01..04 | pass 2026-11-07 |
| US-004 | DONE | TC-004-01..04 | pass 2026-11-10 |
| US-005 | DONE | TC-005-01..04 | pass 2026-11-10 |
| US-006 | DONE | TC-006-01..09 | pass 2026-11-07 |
| US-007 | DONE | TC-007-01..05 | pass 2026-11-10 |
| US-010 | READY | TC-010-01..09 | — |
| US-011 | READY | TC-011-01..08 | — |
| US-012 | READY | TC-012-01..05 | — |
| US-013 | READY | TC-013-01..06 | — |
| US-014 | DECISION-NEEDED | TC-014-01..04 | — |
| US-020 | READY | TC-020-01..06 | — |
| US-021 | READY | TC-021-01..06 | — |
| US-022 | READY | TC-022-01..07 | — |
| US-023 | READY | TC-023-01..08 | — |
| US-024 | READY | TC-024-01..05 | — |
| US-030 | READY | TC-030-01..10 | — |
| US-031 | READY | TC-031-01..07 | — |
| US-032 | READY | TC-032-01..10 | — |
| US-033 | READY | TC-033-01..08 | — |
| US-034 | READY | TC-034-01..05 | — |
| US-035 | READY | TC-035-01..08 | — |
| US-036 | READY | TC-036-01..06 | — |
| US-037 | READY | TC-037-01..06 | — |
| US-038 | READY | TC-038-01..07 | — |
| US-039 | BLOCKED-BY-DATA | TC-039-01 | — |
| US-040 | READY | TC-040-01..06 | — |
| US-041 | READY | TC-041-01..04 | — |
| US-042 | READY | TC-042-01..06 | — |
| US-043 | BLOCKED-BY-DATA | TC-043-01 | — |
| US-050 | READY | TC-050-01..10 | — |
| US-051 | READY | TC-051-01..11 | — |
| US-052 | READY | TC-052-01..10 | — |
| US-053 | READY | TC-053-01..08 | — |
| US-054 | READY | TC-054-01..06 | — |
| US-055 | READY | TC-055-01..07 | — |
| US-056 | READY | TC-056-01..07 | — |
| US-057 | READY | TC-057-01..07 | — |
| US-058 | BLOCKED-BY-DATA | TC-058-01 | — |
| US-059 | READY | TC-059-01..07 | — |
| US-060 | READY | TC-060-01..10 | — |
| US-061 | READY | TC-061-01..06 | — |
| US-062 | DECISION-NEEDED | TC-062-01..03 | — |
| US-063 | READY | TC-063-01..04 | — |
| US-070 | READY | TC-070-01..06 | — |
| US-071 | READY | TC-071-01..06 | — |
| US-072 | READY | TC-072-01..06 | — |
| US-073 | READY | TC-073-01..05 | — |
| US-074 | READY | TC-074-01..07 | — |
| US-075 | READY | TC-075-01..04 | — |
| US-076 | READY | TC-076-01..07 | — |
| US-077 | BLOCKED-BY-DATA | TC-077-01 | — |
| US-078 | READY | TC-078-01..05 | — |
| US-080 | READY | TC-080-01..08 | — |
| US-081 | READY | TC-081-01..06 | — |
| US-082 | DECISION-NEEDED | TC-082-01..02 | — |
| US-083 | READY | TC-083-01..06 | — |
| US-084 | READY | TC-084-01..06 | — |
| US-085 | BLOCKED-BY-DATA | TC-085-01 | — |
| US-086 | READY | TC-086-01..04 | — |
| US-090 | READY | TC-090-01..12 | — |
| US-091 | BLOCKED-BY-DATA | TC-091-01 | — |
| US-092 | READY | TC-092-01..06 | — |
| US-093 | READY | TC-093-01..07 | — |
| US-094 | BLOCKED-BY-DATA | TC-094-01 | — |
| US-100 | READY | TC-100-01..05 | — |
| US-101 | READY | TC-101-01..07 | — |
| US-102 | READY | TC-102-01..04 | — |
| US-103 | BLOCKED-BY-DATA | TC-103-01..02 | — |
| US-104 | READY | TC-104-01..03 | — |
| US-110 | READY | TC-110-01..04 | — |
| US-111 | READY | TC-111-01..06 | — |
| US-112 | READY | TC-112-01..06 | — |
| US-113 | READY | TC-113-01..06 | — |
| US-114 | BLOCKED-BY-DATA | TC-114-01 | — |
| US-120 | BLOCKED-BY-DATA | TC-120-01..02 | — |
| US-121 | DECISION-NEEDED | TC-121-01 | — |
| US-122 | BLOCKED-BY-DATA | TC-122-01 | — |
| US-123 | BLOCKED-BY-DATA | TC-123-01..02 | — |
| US-124 | BLOCKED-BY-DATA | TC-124-01 | — |
| US-130 | READY | TC-130-01..04 | — |
| US-131 | READY | TC-131-01..03 | — |
| US-132 | READY | TC-132-01..04 | — |
| US-133 | READY | TC-133-01..06 | — |
| US-134 | READY | TC-134-01..02 | — |
| US-140 | READY | TC-140-01..05 | — |
| US-141 | READY | TC-141-01..03 | — |
| US-142 | READY | TC-142-01..02 | — |
| US-143 | READY | TC-143-01..02 | — |
| US-144 | READY | TC-144-01..02 | — |
| US-145 | DECISION-NEEDED | TC-145-01..02 | — |
| US-160 | DECISION-NEEDED | TC-160-01 | — |
| US-161 | DECISION-NEEDED | TC-161-01 | — |
| US-162 | DECISION-NEEDED | TC-162-01 | — |
| US-163 | DECISION-NEEDED | TC-163-01 | — |
