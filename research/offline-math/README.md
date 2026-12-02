# Offline Math Reference Scripts

These standalone scripts are **reference-only** historical math and sizing explorations relocated from `verification_tests/`.

- **Never run by agents or CI** (see `CLAUDE.md` §9 and `AGENTS.md` §9).
- **Never imported** by `backend/` or `frontend/`.
- **Planned conversion:** Replace each script with clean-room unit tests or time-boxed spikes inside its target story:
  - `stress_test_cloud_path.mjs` → `US-052` (revision cloud arc unit tests)
  - `verify_datum_and_coordinate_math.mjs` / `.py` → `US-042` & `US-111` (2D `%` pin & 3D normal pick unit tests)
  - `verify_step_context_sizing.py` → `US-102` / `US-143` (STEP summary sizing spike)
  - `verify_face_id_draco_and_shader.py` → `US-142` (3D face packaging & highlight spike)
