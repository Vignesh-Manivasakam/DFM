# US-034 Drive switching (Team / My drive)
Epic: EPIC-04 File library / Product: both / Status: READY
Suggested model tier: small-ok — wiring the rail to the list filter and upload target.
Size: S

## Story
As a user, I want to switch between the team drive and my personal drive, so that I can keep private work separate.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Left rail Team / My drive; list title is the drive name ("a") with a dropdown chevron | EV `authenticated_team_view.png` | OBSERVED | High |
| Drives `team` and `personal` | EV query `drives` | OBSERVED | High |
| `?drive=<id>` on the dashboard | E §1.2 | INFERRED | Medium |
| ReviewFile `location.drive {id, kind, name}` | EV drawing detail | OBSERVED | High |

## Detailed requirements
- `/files?drive=team` and `?drive=personal` resolve to the drive ids from `GET /api/drives/` (US-020); no `drive` param = team drive.
- The list title shows the drive name ("My drive" for personal).
- Uploads (US-031) and new folders (US-033) go to the current drive; the upload request sends `drive_id`.
- `POST /api/files/` accepts `drive_id`; it must be one of the user's drives (team drive, or own personal drive) else 404.
- ReviewFile detail includes `location: {"drive": {"id","kind","name"}, "folder": null|{"id","name"}}` (OBSERVED shape for drive; folder ASSUMED).
- Personal drive files are visible only to their owner, also through detail endpoints (404 for others, including admins) [ASSUMED].

## Acceptance criteria
1. Clicking "My drive" lists only my personal files and the title reads "My drive".
2. Uploading while in My drive creates the file in my personal drive.
3. A teammate (even admin) gets 404 for my personal file detail.
4. ReviewFile detail shows `location.drive.kind`.

## Out of scope
Moving files between drives; sharing personal files.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-034-01 | integration | upload with personal `drive_id` | file in personal drive |
| TC-034-02 | integration | upload with another user's personal drive id | 404 |
| TC-034-03 | integration | admin GET teammate's personal file | 404 |
| TC-034-04 | integration | detail `location` | drive kind/name present |
| TC-034-05 | component | rail My drive (MSW drives) | list called with personal drive id, title "My drive" |

## Agent hints
1. Tests in `files/tests/test_drives.py`, component test in `features/library/FileListPage.test.tsx`.
2. Add a `useCurrentDrive()` hook that maps the URL param to a drive; pass `drive_id` to list, upload and folder calls; add `location` to the detail serializer.
- Files: files/serializers.py, files/services.py, frontend/src/api/useDrives.ts, src/features/library/FileListPage.tsx, src/features/library/UploadDropzone.tsx.
- Verify: `cd backend && uv run pytest files -q`; `cd frontend && npm run test -- src/features/library`.

## Dependencies
US-032.

## Context pack
- this story; backend/teams/views.py (drives); frontend/src/features/library/
