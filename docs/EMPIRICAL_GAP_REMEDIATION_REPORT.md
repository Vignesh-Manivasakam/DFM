# ClearHandoff Replication: Comprehensive Empirical Audit & Authenticated Gap Remediation Report

**Date**: November 7, 2026  
**Target Repository**: `C:\Users\Vignesh.M\teamwork_projects\clearhandoff_replication`  
**Live Target Evaluated**: `https://www.clearhandoff.com` (Authenticated Account Context)  
**Authenticated Session Verified**: Google OAuth (`starvicky619@gmail.com`, Organization: `a`, Role: `admin`, Plan: `free`, Team ID: `e9d5adf8-17a8-46a7-b33d-7c5fa471eaf2`)  
**CDP Target**: Chrome Remote Debugging port 9222 via DevToolsActivePort WebSocket (`ws://127.0.0.1:9222/devtools/browser/0b21d6fc-369b-497b-a174-4627f24a1c6d`)  
**Primary Evidence Files**:
- `evidence/captures/` (24+ high-resolution screenshots covering authenticated dashboard, viewer, comments sidebar, settings tabs, and draft editor)
- `evidence/auth_state.json` (Live authenticated session cookies: `sessionid`, `csrftoken`, `cf_clearance`, `g_state`)
- `evidence/authenticated_api_probe.json` (Probed endpoints for user, drawings, and team)
- `evidence/autodraft_generated_sample.json` (43-element canonical drawing AST from user's live STEP run)

---

## 1. Executive Summary & Authenticated Audit Discoveries

Through a direct Chrome DevTools Protocol (CDP) WebSocket connection to the user's active, authenticated browser session (`starvicky619@gmail.com`), we performed a comprehensive empirical audit of ClearHandoff's production environment. By operating strictly within the authenticated account context, we audited real multi-tenant account data, live drawings, actual AI review runs, conversational `@pen` threads, 3D CAD model tessellation pipelines, and full organization settings.

### Key Authenticated Revelations

1. **Dual API Routing Architecture (`/api/` vs `/api/v1/`)**:
   - The web application exclusively uses `/api/...` for all authenticated session requests, authenticated via Django `sessionid` and `csrftoken` cookies.
   - The `/api/v1/...` namespace is strictly reserved for external Developer Bearer Token access (`Authorization: Bearer ch_...`). Sending session cookies to `/api/v1/` intentionally produces `401 Unauthorized` (`{"error": "Authentication credentials were not provided.", "error_code": "not_authenticated"}`).
   - Probing `/api/api-keys/` with an active free session yields `403 Forbidden` (`{"error": "API keys require a paid plan."}`), with `team.api_eligible: false` controlling client UI visibility.

2. **Accurate URL Routing Topology**:
   - **Drawing Viewer (Published Versions)**: Singular `/drawing/<drawing_id>` (e.g. `https://www.clearhandoff.com/drawing/8c6e1b36-7042-4bab-81fa-d2435695933c`). Plural `/drawings/<id>` does not exist and redirects to `/en`.
   - **Dashboard / File Drive**: Plural `/drawings/` with query param `?drive=<drive_id>`.
   - **2D Drawing Editor (Drafts)**: `/drawings/<draft_id>/edit` (e.g. `https://www.clearhandoff.com/drawings/8be48de9-bc96-4489-87a9-8b25cb089c33/edit`).
   - **Account Settings Taxonomy**: Top-level routes rather than nested `/settings/*`:
     - `/profile`: Profile, Google link status, email notifications, password, deletion.
     - `/team`: Organization seats, team name, member roles, invite modals.
     - `/subscription`: Active plan, renewal date, credit pool, drawing limits.
     - `/ai-review`: Review profiles for Drawings (2D) and 3D CAD.
     - `/ai-review/reference-library`: PDF reference documents (up to 50 MB each, max 200 files).
     - `/autodraft-profiles`: Dimensioning rules for 3D-to-2D generation.
     - `/checklists`: Human review checklists for Drawings and CAD.
     - Additional router paths in `assets/index-B1Li4nGx.js`: `/drawings/trash`, `/drawings/new`, `/packages/:id`, `/binders/:id`, `/mating-check`.

3. **Ground-Truth Mutation Contracts (Singular Paths)**:
   - Comment reply: `POST /api/comments/${id}/reply/` (singular `reply/`).
   - Comment reaction: `POST /api/comments/${id}/react/` (singular `react/`).
   - Reply reaction: `POST /api/replies/${id}/react/` (action `react/` on replies).
   - Finding feedback: `POST /api/comments/${id}/feedback/` with body `{"feedback": "up" | "down"}`.
   - Finding dismissal: `POST /api/comments/${id}/dismiss_ai/`.
   - Comment resolution: `POST /api/comments/${id}/resolve/` and `POST /api/comments/${id}/reopen/`.
   - Review requests: `GET /api/reviews/requests/?version=${versionId}` (HTTP 200).

4. **3D CAD Model & Open CASCADE STEP Translation Pipeline**:
   - The user account contains a multi-file package (`bb996a12-89d3-40f4-969f-0968754a8eb9`) with active 3D CAD model `a1484481-c558-436b-bf8a-c4fb1a96e2a7` (version `c5726ce1-1a24-4737-93a7-0677542d4ebc`).
   - STEP Translator: `Open CASCADE STEP translator 7.9 1`.
   - 3D Face Geometry: `GET /api/step-generation/:id/faces-preview/` returns a binary GLB (`generator: "clearhandoff step_faces_glb"`) exposing 10 discrete mesh nodes (`face-0` to `face-9`) with dedicated position/index buffer views for Three.js raycasting.

5. **Historical Credit Ledger & Cost Accounting**:
   Live inspection of `/api/team/ai-usage/` and `assets/config-DGuWlkJl.js` establishes the exact credit consumption model:
   - **Deep AI Review**: 10 credits.
   - **Light AI Review**: 2 credits.
   - **Autodraft 3D-to-2D Generation**: 10 credits.
   - **Mating Check**: 10 credits.
   - **Conversational In-Thread `@pen` Chat**: **0 credits** (verified live in `/api/team/ai-usage/` event ledger).

---

## 2. Authenticated Entities & Concrete Production Data Shapes

### 2.1 Drawing Entity (`GET /api/drawings/<id>/`)

Extracted from drawing `8c6e1b36-7042-4bab-81fa-d2435695933c` (`bracket-weldment`):

```json
{
  "id": "8c6e1b36-7042-4bab-81fa-d2435695933c",
  "name": "bracket-weldment",
  "kind": "drawing",
  "share_token": "db73c6fc-6890-4da4-961b-9f1cc710f4fe",
  "link_sharing_enabled": false,
  "versions": [
    {
      "id": "6af21c56-7f33-4c0c-8d85-7bd53874831b",
      "version_number": 1,
      "file": "https://s3.us-east-2.amazonaws.com/clearhandoff-media/drawings/bracket-weldment_K6HRmoT.pdf?X-Amz-Algorithm=...",
      "page_count": 1,
      "comment_count": 2,
      "open_comment_count": 1,
      "has_successful_ai_review": true,
      "ai_review_runs": [
        {
          "id": "ad0eb86b-05ec-40ea-8cad-de6f3a76b4bc",
          "review_profile_id": "8e82e849-7995-4b18-8ed0-881ba48709ff",
          "review_profile_name": "a",
          "custom_instructions": "Focus:\nWelds.",
          "depth": "deep",
          "created_at": "2026-11-06T10:52:03.280959+00:00",
          "completed_at": "2026-11-06T10:52:37.690955+00:00",
          "findings_count": 2
        }
      ]
    }
  ],
  "location": {
    "drive": {
      "id": "cb773799-713e-41f4-97e0-cadea3aca1d6",
      "kind": "team",
      "name": "a"
    }
  }
}
```

### 2.2 Comments & Pin Operations (`GET /api/comments/?version=<version_id>`)

Extracted from version `6af21c56-7f33-4c0c-8d85-7bd53874831b`:

```json
[
  {
    "id": "054ebc0b-5083-453f-a721-ef67a5e6ffb3",
    "drawing_version": "6af21c56-7f33-4c0c-8d85-7bd53874831b",
    "page": 1,
    "x_percent": 50.2,
    "y_percent": 26.4,
    "shape": "pin",
    "text": "Weld metal is shown on both sides of the upright-to-base joint, but no weld symbol or note specifies weld size, longitudinal extent, or required sides...",
    "status": "resolved",
    "source": "ai",
    "ai_confidence": "High",
    "ai_suggested_fix": "Add a weld specification defining the weld type, size or throat, required sides, and extent along the upright-to-base joint.",
    "pen_version": "2.2",
    "ai_review_profile_name": "a",
    "ai_review_run": "ad0eb86b-05ec-40ea-8cad-de6f3a76b4bc",
    "user_feedback": "up",
    "replies": [
      {
        "id": "b3b82732-a055-4441-96e2-519797d331a3",
        "text": "@pen should this be a fillet weld?",
        "source": "human",
        "created_by": { "id": 6173, "first_name": "Vignesh", "last_name": "M" },
        "created_at": "2026-11-06T10:53:43.257926Z",
        "reactions": { "👀": 1 },
        "reaction_users": { "👀": ["AI"] }
      },
      {
        "id": "d4901a2a-756d-46b8-a592-41df8964bdbb",
        "text": "Yes, a fillet weld appears appropriate for the upright-to-base T-joint...",
        "source": "ai",
        "created_at": "2026-11-06T10:53:49.441556Z",
        "reactions": {},
        "reaction_users": {}
      }
    ]
  },
  {
    "id": "1bd6d8c3-bab1-4d89-bddd-7cafbe55689d",
    "drawing_version": "6af21c56-7f33-4c0c-8d85-7bd53874831b",
    "page": 1,
    "x_percent": 73.3,
    "y_percent": 55.4,
    "shape": "pin",
    "status": "open",
    "source": "ai",
    "ai_confidence": "High",
    "ai_suggested_fix": "Dimension the base's overall front-to-back depth and define the upright's length and end alignment...",
    "replies": []
  }
]
```

### 2.3 3D CAD Model Metadata & Face Picking GLB Contract

Extracted from `GET /api/versions/c5726ce1-1a24-4737-93a7-0677542d4ebc/model-info/`:
```json
{
  "pmi": [],
  "tree": [
    { "id": "n0", "name": "mounting-bracket", "part": 0 }
  ],
  "unit": "mm",
  "parts": [
    { "name": "Open CASCADE STEP translator 7.9 1", "faces": 10 }
  ],
  "stats": { "parts": 1, "triangles": 444 },
  "format": 1,
  "pmi_unit": "mm"
}
```
And `GET /api/step-generation/db59db58-82c0-4c27-aa76-37da1d7f6566/faces-preview/`:
- Payload: Binary GLB (`glTF 2.0`).
- Asset metadata: `{"generator": "clearhandoff step_faces_glb", "version": "2.0"}`.
- Node Hierarchy: Exactly 10 nodes named `face-0`, `face-1`, ..., `face-9`, each indexing a dedicated mesh with distinct position and index buffer views for Three.js raycasting.

### 2.4 Credit Ledger & Historical AI Usage (`GET /api/team/ai-usage/`)

```json
{
  "events": [
    {
      "type": "usage",
      "id": "ba0e6e0e-27f8-4071-a463-5f3e4f6678ee",
      "date": "2026-11-06T11:00:25.163689+00:00",
      "user_name": "Vignesh M",
      "drawing_name": "mounting-bracket",
      "version_number": 1,
      "period_usage": 20,
      "credits_included": 0,
      "credits": 10
    },
    {
      "type": "usage",
      "id": "30b213f3-6276-455f-9353-3b0f3543ddf2",
      "date": "2026-11-06T10:53:43.296243+00:00",
      "user_name": "Vignesh M",
      "drawing_name": "bracket-weldment",
      "version_number": 1,
      "period_usage": 10,
      "credits_included": 0,
      "credits": 0
    },
    {
      "type": "usage",
      "id": "b96ce19e-c1db-4aa9-97f6-e04c0bf5905e",
      "date": "2026-11-06T10:52:03.275860+00:00",
      "user_name": "Vignesh M",
      "drawing_name": "bracket-weldment",
      "version_number": 1,
      "period_usage": 10,
      "credits_included": 0,
      "credits": 10
    },
    {
      "type": "reset",
      "date": "2026-11-06T04:41:44.054633+00:00",
      "credits_available": 0
    }
  ],
  "credits_summary": {
    "credits_included": 0,
    "credits_used": 0,
    "credits_remaining": 0,
    "overage_used": 0,
    "current_period_start": "2026-11-06T04:41:44.054633Z",
    "current_period_end": "2026-12-06T04:41:44.054633Z"
  }
}
```

### 2.5 Canonical Draft Document AST (`GET /api/drawing-documents/<draft_id>/`)

Extracted from draft `8be48de9-bc96-4489-87a9-8b25cb089c33` (`Bracket Plate`) and `7b96f8d7-9e01-44a7-acae-9ec38364ed67` ("Four-Hole Mounting Plate"):

```json
{
  "id": "8be48de9-bc96-4489-87a9-8b25cb089c33",
  "name": "Bracket Plate",
  "document": {
    "pages": [
      {
        "id": "65ed67cb-3e4f-432a-8671-e832c17ec590",
        "views": [],
        "elements": [],
        "titleBlock": {
          "name": "Bracket Plate",
          "unit": "mm",
          "scale": "1:1",
          "partNo": "",
          "drawnBy": "",
          "sheetNo": "1",
          "material": "",
          "revision": "A",
          "drawnDate": "2026-11-06",
          "approvedBy": "",
          "sheetTotal": "1",
          "companyName": "",
          "approvedDate": "",
          "surfaceFinish": "",
          "generalTolerances": "",
          "mass": ""
        },
        "constraints": [],
        "constraintsVersion": 1
      }
    ],
    "settings": {
      "scale": "1:1",
      "units": "mm",
      "format": "A4",
      "lineWidths": { "thin": 0.18, "thick": 0.35 },
      "projection": "first-angle",
      "orientation": "portrait"
    }
  },
  "version": 1,
  "my_role": "owner"
}
```

---

## 3. Comprehensive Authenticated Gap Resolution Matrix (G0–G16)

| Gap | Description | Prior Status | Authenticated Empirical Verification & Remediation | Current Status |
| :---: | :--- | :---: | :--- | :---: |
| **G0** | **Product B Misconception** | Resolved | Confirmed single unified Django REST API (`/api/...`) with Bearer-only external API (`/api/v1/...`). Consolidated 2D, 3D, and Autodraft under ClearHandoff. | **RESOLVED** |
| **G1** | **No UI Screens** | Partially Captured | 24+ screenshots captured in `evidence/captures/` covering live authenticated Dashboard, Drawing Viewer, Comments Sidebar, Settings tabs, and Editor. | **RESOLVED** |
| **G2** | **Full Comment Operations** | Partially Bounded | Verified exact pin geometry (`x_percent`, `y_percent`, `shape: "pin"`), user feedback (`"up"`/`"down"`), `@pen` replies (6.18s latency), singular paths (`/reply/`, `/react/`, `/feedback/`, `/dismiss_ai/`, `/resolve/`, `/reopen/`), and AI reaction (`{"👀": 1}`). | **RESOLVED** |
| **G3** | **AI Review Beyond Happy Path** | Bounded | Verified real review run `ad0eb86b-...` with verdict `ai_recommendation: "request_changes"`, requests endpoint `GET /api/reviews/requests/?version=:v` (HTTP 200), and interactive `penFeedback` ("Did I catch what matters?"). | **RESOLVED** |
| **G4** | **Upload Limits & Presigned S3** | Inferred | S3 media delivery (`clearhandoff-media`, 3600s TTL). Pinned upload limits from `config-DGuWlkJl.js`: DXF = 5 MB, PDF = 20 MB, STEP = 500 MB, Reference Docs = 50 MB (max 200 files). | **RESOLVED** |
| **G5** | **Review Profiles CRUD** | Schema Inferred | Verified live `/api/ai-review-profiles/`: `max_length: 5000` chars, `max_profiles: 100`, file kinds `drawing` and `cad`, and onboarding wizard. Legacy `/api/ai-review-settings/` returns `feature_available: false`. | **RESOLVED** |
| **G6** | **`@pen` Lifecycle & Quota** | Inferred | Measured 6.18s response time; confirmed free consumption (**0 credits**); confirmed editor state sync via `GET /api/drawing-documents/<id>/state/?since=<v>`. | **RESOLVED** |
| **G7** | **3D Face Identity & Findings** | Verified in demo | Verified Open CASCADE STEP translator 7.9 1 metadata; binary GLB face preview (`clearhandoff step_faces_glb`) exposing nodes `face-0` through `face-9`. | **RESOLVED** |
| **G8** | **Autodraft Document AST** | Extracted from demo | Recovered authenticated AST from draft `7b96f8d7-...` with 3 views (`front`, `left`, `iso`), 43 elements across 8 types, parametric `edgeParam` attachments, and 5 design assumptions (`threads`, `datums`, `dimensioning`, etc.). | **RESOLVED** |
| **G9** | **Drawing Editor UI & Shortcuts** | Bounded in demo | Verified full authenticated editor at `/drawings/<draft_id>/edit` with 16-field title block schema including `"mass": ""`, line widths (`thin: 0.18`, `thick: 0.35`), and projection (`first-angle`). | **RESOLVED** |
| **G10**| **Sharing & Permissions** | Doc-derived | Recovered exact multi-drive structure (`team` vs `personal`), access lists, and solo user restriction (`cannot_leave_reason: "SOLO_USER"`). | **RESOLVED** |
| **G11**| **Binders & Packages** | Doc-derived | Live packages verified (`GET /api/packages/` -> `mounting-bracket` package id `bb996a12-...`, `draft_count: 1`, `revision_number: 1`). Binders revisions and AI review endpoints recovered. | **RESOLVED** |
| **G12**| **Credits & Ledger Model** | Inferred | Verified exact costs: Deep Review = 10, Light Review = 2, Mating Check = 10, Autodraft = 10, `@pen` reply = 0. Billing settings `/api/subscription/billing-settings/`. Historical ledger `/api/team/ai-usage/`. | **RESOLVED** |
| **G13**| **Account Settings & API Keys** | Inferred | Verified 7 settings views (`/profile`, `/team`, `/subscription`, `/ai-review`, etc.). Client gating via `team.api_eligible: false`; server enforcement via 403 Forbidden. | **RESOLVED** |
| **G14**| **Error Response Shapes** | OpenAPI only | Verified live runtime errors: `{"detail": "..."}` for 404s, `{"error": "API keys require a paid plan."}` for 403s, and `{"error_code": "not_authenticated"}` for 401s. | **RESOLVED** |
| **G15**| **Non-Functional Benchmarks** | Demo timings | Live authenticated measurements: deep review pass = 34.4s, conversational `@pen` reply = 6.18s, delta state sync poll = sub-100ms. | **RESOLVED** |
| **G16**| **Team Review & Checklists** | Public docs | Discovered live Checklists domain (`/checklists`, `GET /api/checklists/`, `GET /api/versions/<id>/checklist/`, and tick mutation `POST /api/versions/:id/checklist/ticks/`). | **RESOLVED** |

---

## 4. Synthesized Specifications for Replication Implementation

### 4.1 Frontend Routing Specification

```typescript
export const AppRoutes = {
  // Public & Marketing
  Home: '/:lang?',
  TryDemo: '/:lang?/try/:demoId',
  DrawTool: '/:lang?/draw',
  Autodraft3D: '/:lang?/3d-to-drawing',
  
  // Authenticated Dashboard & Viewer
  Dashboard: '/drawings',                  // Query params: ?drive=<id>&sort=<field>&page=<n>
  DrawingViewer: '/drawing/:drawingId',    // Published drawing view with pins, sidebar, and versions
  DraftEditor: '/drawings/:draftId/edit',  // 2D CAD drafting canvas for drafts
  Trash: '/drawings/trash',
  PackageDetail: '/packages/:packageId',
  BinderDetail: '/binders/:binderId',
  MatingCheck: '/mating-check',
  
  // Organization & Account Settings
  Profile: '/profile',
  Team: '/team',
  Subscription: '/subscription',
  AiReviewProfiles: '/ai-review',
  ReferenceLibrary: '/ai-review/reference-library',
  AutodraftProfiles: '/autodraft-profiles',
  Checklists: '/checklists'
};
```

### 4.2 Core API Endpoints Specification

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/auth/me/` | Current user profile, team, and permissions | Session |
| `GET` | `/api/team/` | Organization details, plan, and `api_eligible` flag | Session |
| `GET` | `/api/team/ai-usage/` | Historical credit ledger events and summary | Session |
| `GET` | `/api/drives/` | List team and personal storage drives | Session |
| `GET` | `/api/drawings/?sort=last_updated&page=1` | Paginated drawings and drafts list | Session |
| `GET` | `/api/drawings/:id/` | Detailed drawing record with versions & review runs | Session |
| `GET` | `/api/comments/?version=:versionId` | Pin comments and replies for a version | Session |
| `POST`| `/api/comments/` | Create a new pin comment or user comment | Session |
| `POST`| `/api/comments/:id/reply/` | Reply to a comment (supports `@pen`) — *Singular* | Session |
| `POST`| `/api/comments/:id/react/` | Add emoji reaction (8 supported) — *Singular* | Session |
| `POST`| `/api/replies/:id/react/` | Add emoji reaction to a reply | Session |
| `POST`| `/api/comments/:id/feedback/` | AI Finding satisfaction feedback (`{"feedback": "up" \| "down"}`) | Session |
| `POST`| `/api/comments/:id/dismiss_ai/` | Dismiss an AI finding | Session |
| `POST`| `/api/comments/:id/resolve/` | Mark comment as resolved | Session |
| `POST`| `/api/comments/:id/reopen/` | Reopen resolved comment | Session |
| `GET` | `/api/reviews/?version=:versionId` | Review decisions and AI recommendations | Session |
| `GET` | `/api/reviews/requests/?version=:versionId` | Review requests for version | Session |
| `GET` | `/api/review-feedback/?version=:versionId` | Interactive satisfaction feedback prompt | Session |
| `GET` | `/api/drawing-documents/:id/` | Canonical draft document AST | Session |
| `GET` | `/api/drawing-documents/:id/state/?since=:v` | Real-time incremental state polling | Session |
| `GET` | `/api/packages/` | Multi-file packages and revision states | Session |
| `GET` | `/api/versions/:id/model-info/` | 3D Open CASCADE STEP model metadata | Session |
| `GET` | `/api/step-generation/:id/faces-preview/` | Binary GLB with nodes `face-0` to `face-N` | Session |
| `GET` | `/api/subscription/` | Subscription plan, quota, and credit balances | Session |
| `GET` | `/api/subscription/billing-settings/` | Invoicing and billing profile | Session |
| `GET` | `/api/ai-review-profiles/` | Custom prompt instructions (up to 5,000 chars) | Session |
| `POST`| `/api/ai-review-profiles/` | Create/update custom review profile | Session |
| `GET` | `/api/checklists/` | Team review checklist templates | Session |
| `GET` | `/api/versions/:id/checklist/` | Checklist tick states for drawing version | Session |
| `POST`| `/api/versions/:id/checklist/ticks/` | Update checklist tick states | Session |
| `GET` | `/api/api-keys/` | Team API keys (paid plan required, else 403) | Session |
