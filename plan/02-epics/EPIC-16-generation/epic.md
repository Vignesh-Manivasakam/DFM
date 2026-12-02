# EPIC-16 Generation: Autodraft and drawing editor
Product: B (output is a 2D drawing, so it touches A as well)
Status: in scope to try in v1 (D-31), pending spike US-145 (remove if it does not perform well).

## Goal
Generate a dimensioned 2D drawing from a STEP part, edit it in a browser drawing editor with versioned saves, and export it as DXF, SVG or PDF.

## What is known (evidence)
- Autodraft run: preview → generate → poll status → document (P3 §1.2, §2.8).
- Generated document structure: pages[] with views (front/left/iso, origin, scale), elements (8 types, connected by `startConnection`/`endConnection`), titleBlock (16 fields), plus constraints; document settings (A4, first-angle, line widths 0.18/0.35); assumptions[] with `source: "guess"` (EV `autodraft_generated_sample.json`, `authenticated_draft_editor_queries.json`).
- Versioned sync: `POST /api/drawing-documents/{id}/sync/ {base_version, changes:[{path, value}]}` → `{version, updated_at}`; `GET .../state/?since=<v>` → `{version, presence}`; editor polls state (P3 §2.7; EV perf entries).
- Editor route `/drawings/<draft_id>/edit`; drafts appear in the file list as `type: "draft"` with a DRAFT badge; `my_role: owner` (EV).
- Exports DXF/SVG/PDF endpoints (P2 §2.5, bundle only).
- Autodraft profiles settings page ("How the assistant dimensions your team's drawings from 3D models…") (EV settings text).

## What is missing (captures G8, G9)
Full set of editor operations and their payloads; conflict behaviour on stale `base_version`; presence entries; exports; how assumptions are edited and regenerated; Autodraft profiles content.

## Stories
| ID | Title | Status |
|---|---|---|
| US-160 | Autodraft: generate a drawing from STEP | READY (D-31, pending US-145) |
| US-161 | Drawing document model and versioned sync | READY (D-31, pending US-145) |
| US-162 | Drawing editor UI | READY (D-31, pending US-145) |
| US-163 | Drawing document exports | READY (D-31, pending US-145) |

If OQ-09 = go, expect this epic to be re-split into 8–12 stories after captures G8/G9 (the editor alone is several stories).

## Exit criteria
Defined after the decision.
