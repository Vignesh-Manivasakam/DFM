# US-131 Backup and restore
Epic: EPIC-14 Operations / Product: both / Status: READY
Suggested model tier: small-ok — scripts and a runbook.
Size: S

## Story
As an operator, I want scripted backups of the database and stored files and a tested restore, so that a disk failure doesn't lose reviews.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Single PC, Postgres in Docker, files on local disk | DR-03, DR-07, DR-14 | plan decision (PROVISIONAL, OQ-03) | — |
| Backup frequency and retention | — | ASSUMED (daily, keep 14) | — |

## Detailed requirements
- `ops/backup.ps1` (Windows) and `ops/backup.sh` (Linux/WSL): `docker compose exec -T db pg_dump -U $POSTGRES_USER -Fc $POSTGRES_DB > backups/<timestamp>/db.dump`; copy `MEDIA_ROOT` to `backups/<timestamp>/media` (robocopy /MIR on Windows, rsync on Linux); write `manifest.json` with timestamp, git commit, row counts of main tables (from `manage.py backup_counts`), file count and total bytes.
- Retention: delete backup folders older than `BACKUP_KEEP_DAYS` (default 14).
- Target folder from `BACKUP_DIR` env (should be another disk or a network share).
- `ops/restore.ps1` / `.sh`: stop app and worker, `pg_restore --clean --if-exists`, copy media back, run `manage.py migrate`, then `manage.py backup_counts` and compare with the manifest (fail loudly on mismatch).
- `manage.py backup_counts` prints JSON counts for User, Team, ReviewFile, Version, Comment, AIReviewRun, UsageEvent.
- Runbook `ops/README.md`: schedule via Windows Task Scheduler (daily 02:00), how to restore, how to test a restore monthly.
- No secrets in scripts; read env from `.env`.

## Acceptance criteria
1. Running backup creates a folder with `db.dump`, `media/` and `manifest.json`.
2. Restoring into an empty database reproduces the manifest counts and files.
3. Folders older than the retention are removed.

## Out of scope
Off-site encryption; point-in-time recovery.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-131-01 | unit | `backup_counts` command | JSON with the listed keys |
| TC-131-02 | manual | backup → drop DB volume → restore | counts match manifest; a drawing opens in the viewer |
| TC-131-03 | manual | retention with fake old folders | old folders removed |

## Agent hints
- Files: ops/backup.ps1, ops/backup.sh, ops/restore.ps1, ops/restore.sh, backend/core/management/commands/backup_counts.py (+ ops/README.md).
- Verify: `cd backend && uv run pytest core/tests/test_backup_counts.py -q`; then the manual restore test.
- Stop if: Docker isn't used on the target (OQ-03) — log the question; paths differ.

## Dependencies
US-003.

## Context pack
- this story; docker-compose.yml; .env.example
