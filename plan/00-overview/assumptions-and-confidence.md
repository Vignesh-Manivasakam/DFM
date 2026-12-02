# Assumptions and confidence

What the plan rests on, where the evidence is thin, and what to capture next.

Sources: P1 `CLEARHANDOFF_REPLICATION_ARCHITECTURE_REPORT.md`, P2 `AUTHENTICATED_FEATURES_ARCHITECTURE_REPORT.md`, P3 `LIVE_TRANSACTIONS_ORCHESTRATION_REPORT.md`, RP `docs/replica-plan.md`, E `docs/EMPIRICAL_GAP_REMEDIATION_REPORT.md`, EV raw files in `evidence/`.

## 1. How much to trust each source

| Source | Trust | Why |
|---|---|---|
| EV raw JSON dumps (query cache, team state, drawing detail, profiles, onboarding, autodraft document) | **High** | Real payloads with IDs and timestamps |
| EV screenshots | **Medium-High** | Real UI; two pairs are duplicate files with different names; `authenticated_settings_api_keys.png` actually shows the public home page |
| P3 live payloads | **High** for payloads, **Medium** for its narrative (overclaims, e.g. analyzer list) | |
| E report | **Medium** where EV backs it; **Low** for claims with no evidence file (faces-preview GLB structure, 401/403 messages, mating-check cost, "8 emoji", "max 200 reference files") | Checked against EV on 2026-11-07 |
| P2 bundle map | **Medium-Low**: paths useful, payloads partly guessed; role names were wrong (EV shows admin/member/billing_admin) | |
| P1 public docs content (profiles text, limits, pricing, OpenAPI) | **Medium** | Transcribed, not saved as primary sources |
| P1 §4–§8 designed pipelines | **Not evidence** | The authors' architecture proposals |

## 2. Assumptions the plan relies on (ASSUMED)

| ID | Assumption | Used by | How to confirm |
|---|---|---|---|
| A-01 | Product A = vendor's 2D line, Product B = vendor's 3D line | everything | Confirmed by product owner 2026-11-07 |
| A-02 | Internal users only; no external guests | EPIC-13 | OQ-08 |
| A-03 | One team per user, many teams per system | EPIC-03 | OQ-06 |
| A-04 | Frontier API may receive drawing page images | EPIC-08 | OQ-04 |
| A-05 | Organisation SSO is OIDC | US-014 | OQ-02 |
| A-06 | Single Windows PC with Docker Desktop | DR-04, DR-14 | OQ-03 |
| A-07 | Usage recorded, not limited | US-062 | OQ-05 |
| A-08 | Edit/delete allowed only for one's own comments and replies | US-056 | capture G2 step 3 with two users (needs 2 accounts) |
| A-09 | The assistant's 👀 reaction is removed when the answer arrives | US-076 | capture G6 step 2 |
| A-10 | Assistant question quota counted per user per period, default 20 | US-076 | capture G6 step 4 |
| A-11 | 3D comment location stored in `anchor` as `{target: {part_index, face_index}, extra_faces, hit_point, hit_normal, view: {eye, look_at}}` | US-112 | internal schema |
| A-12 | 3D finding = comment with `anchor.target` and `anchor.extra_faces` | US-103, US-114 | internal schema |
| A-13 | One mesh per part + face map file (not per-face meshes) | US-101, US-110 | spike US-142 |
| A-14 | Trash keeps files until permanently deleted | US-035 | OQ-14 |
| A-15 | Folders: tree per drive, delete only when empty | US-033 | capture G1 (folder kebab menu) |
| A-16 | Adding a team member by email of an internal user (no email invites) | US-023 | OQ-02, OQ-08 |
| A-17 | Fixed set of 8 emoji | US-057 | OQ-11 |
| A-18 | Neutral names: assistant handle `@ai` | US-076 | OQ-13 |
| A-19 | Our own 2D review prompt and output schema produce usable findings | US-071 | US-140/US-141 evaluation |
| A-20 | Performance budgets (first page < 3 s, model visible < 10 s for 50 MB STEP on LAN) | US-134 | measure; agree in decisions log |

## 3. Data gaps that affect the build

Gap IDs refer to `docs/replica-plan.md` §5 (capture steps there and in `plan/03-testing/parity-checklist.md`).

| Gap | Missing | Blocks | Priority |
|---|---|---|---|
| G7 | Full 3D review status response; 3D finding/comment JSON; main viewer GLB | US-103, US-114 (also confirms US-112) | **P0 for Product B** |
| G3 | Failed run, `quick` review mode, cache hit, version-2 carry-over, readout data | US-043, US-058, US-077 (`READY`), US-124 (`DN`) | P1 |
| G2 | Write requests: create pin/cloud, feedback body, react, dismiss payloads | none blocked, but US-051–US-057, US-074 rely on INFERRED bodies | P1 |
| G10 | Share dialog, guest view | US-120 (`READY`, D-30), US-121 (`OUT-OF-SCOPE`) | P1 |
| G11 | Packages, sheet sets, review requests flows | US-091, US-122, US-123 (`READY`) | P2 |
| G4 | ZIP upload; >10-page split; oversize/wrong-type errors | US-039 (`DN`), US-123 (`READY`) | P2 |
| G5 | Reference citation display | US-085 | P2 |
| G13 | Notification emails | US-094 | P2 |
| G8, G9 | Autodraft and editor operations | EPIC-16 | only if OQ-09 = in scope |
| G14 | Error response shapes beyond one 404 | none (we use DRF defaults) | P3 |

## 4. Items needing a separate (legal or permission) decision

Flagged only; they don't change feasibility. Repeated from RP §7, updated:
1. No vendor assistant names or mention handles, visual design, or colours: the plan uses neutral names and Mantine defaults.
2. Vendor review-profile texts (17 in P1/P2): not reused until OQ-10 is decided; US-071 prompt is our own.
3. Code shown as "recovered" from vendor bundles: stories specify behaviour neutrally; agents are told not to copy it.
4. Capture method: E and the `scripts/` folder show automated CDP sessions against the live product. Check the vendor's terms before further capture.
5. Live secrets in the folder: `evidence/auth_state.json` holds session cookies; several JSON files contain signed S3 URLs. Revoke (log out) and redact.
6. Personal data (an email address and name) inside the reports and evidence.
7. Report provenance (authored under another user's path).
8. Company drawings sent to an external AI provider (OQ-04).
