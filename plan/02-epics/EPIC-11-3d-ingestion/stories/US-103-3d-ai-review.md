# US-103 Deterministic-geometry + LLM 3D manufacturability review
Epic: EPIC-11 3D ingestion / Product: B / Status: READY
Suggested model tier: frontier-recommended — combining OCP metric checks with LLM filtering and face validation.
Size: M

## Story
As an engineer, I want automated DFM reviews of 3D STEP models backed by exact kernel measurements and grounded face IDs, so that wall-thickness, hole-ratio, and internal-corner warnings are factually accurate.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| 3D review exists: started/completed 4.9 s apart, `summary`, `recommendation: "approve"`, `credits_charged: 10` | P3 §2.6 | OBSERVED (partial) | High |
| Maximum STEP size for AI review `42.5` MB (`MAX_UPLOAD_MB_STEP_REVIEW`) | `D-37` (`OQ-15`) | FINAL (PO decision) | High |
| 3D profiles (`file_kind: cad`) | EV settings tabs; P1 §2.7 | OBSERVED | High |
| Finding payload and `usage_units` size tiers (`10..140`) | — | Internal schema & placeholder values, tunable | — |

## Detailed requirements
- **Preflight & Metering (`ai/services.py`):** Reject `file_kind="model"` AI review runs when `glb_status != "completed"` (`409`) or `step_file.size > settings.MAX_UPLOAD_MB_STEP_REVIEW * 1024 * 1024` (default `42.5` MB, set by PO decision **`D-37`**, returning `400 {"detail": "Model exceeds maximum size for automated 3D review."}`). Record size-scaled `usage_units` (`10` up to 2.5 MB, `20` up to 7.5 MB, `+10` per ~3 MB up to `140` at 42.5 MB — **placeholder values, tunable**) and emit a `UsageEvent`.
- **Handler (`ai/handlers.py::model_review`):**
  1. Combine `Version.model_info["geometry_summary"]` (`US-102` deterministic hole L/D, minimum wall thickness, sharp internal fillets, undercut axes) with `run.review_profile.instructions` (`cad` profile).
  2. Call `get_provider("model_review").complete_json(...)` with schema: `{summary, recommendation ("approve"|"request_changes"), findings: [{issue, suggested_fix, confidence ("High"|"Medium"|"Low"), check_type ("thin_wall"|"sharp_corner"|"hole_depth"|"undercut"|"general"), measured_mm (number|null), threshold_mm (number|null), face_ids: [str]}]}`.
  3. **Postprocess:** Filter `face_ids` against valid face IDs in `Version.faces_file` (resolving `(part_index, face_index)` metadata); drop findings with zero valid faces.
- **Materialisation:** Create `Comment(source="ai", anchor={"target": {"part_index": first.part_index, "face_index": first.face_index}, "extra_faces": [{"part_index": f.part_index, "face_index": f.face_index}, ...], "hit_point": first.centroid, "hit_normal": first.normal, "view": null}, ...)` + `ReviewDecision(is_ai=True)`.

## Acceptance criteria
1. A fake 3D review on `plate-4holes.step` validates against the schema, drops invalid face IDs like `"face-999"`, and creates `source="ai"` comments with `anchor.target`, `anchor.extra_faces`, `anchor.hit_point`, `anchor.hit_normal`, and `anchor.view=null`.
2. STEP files > 42.5 MB (`D-37`) are rejected with 400 and `"Model exceeds maximum size for automated 3D review."`.
3. `usage_units` matches the STEP size tier and records a `UsageEvent`.

## Out of scope for first version
Multi-body assembly clash/mating solver (`scope-and-goals.md` §5); AP242 PMI rule evaluation; CAD model healing.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-103-01 | integration | run `model_review` on `plate-4holes.step` (fake) | AI comments created with valid `anchor.target` and `anchor.extra_faces` |
| TC-103-02 | unit | size tier calculator (`2.4 MB`, `8 MB`, `43 MB`) | `10`, `30`, 400 validation error |
| TC-103-03 | unit | finding containing `"face-999"` and `"face-2"` | `"face-999"` dropped, `"face-2"` kept |
| TC-103-04 | integration | STEP still converting (`glb_status="pending"`) | 409 |

## Agent hints
- Files: `backend/ai/{handlers.py,schemas.py,materialise.py,services.py,fixtures/model_review.json}`, `backend/config/settings.py` (`MAX_UPLOAD_MB_STEP_REVIEW=42.5`).
- Verify: `cd backend && uv run pytest ai cad -q`.

## Dependencies
- Stories: US-102, US-060, US-072.
- Decision: D-37.

## Context pack
- this story; `US-102`, `plan/01-architecture/hardware-and-models.md` §2
