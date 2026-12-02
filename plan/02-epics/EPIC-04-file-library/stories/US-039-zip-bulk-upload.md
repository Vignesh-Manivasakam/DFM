# US-039 ZIP bulk upload
Epic: EPIC-04 File library / Product: both / Status: DECISION-NEEDED (OQ-19)
Suggested model tier: small-ok — once OQ-19 product rules are decided.
Size: M

## Story
As an engineer, I want to upload a ZIP of drawings, so that a whole release lands in one step.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/files/upload-zip/` multipart file | P2 §2.2 | OBSERVED (bundle path) | Medium |
| ZIP unpacked "into discrete drawings or packages" | P1 §2.2 | OBSERVED (docs, vague) | Low |
| How files are named, foldered, which types are accepted, how errors are reported | — | Unknown | — |

## Decision needed (OQ-19)
See `plan/04-open-questions/open-questions.md` (`OQ-19`) for product decisions required before implementation:
1. Flat import into current folder vs recreating nested `Folder` hierarchy from ZIP directories.
2. Mixed `.zip` (STEP + PDFs) importing as discrete `ReviewFile` rows vs auto-creating a `ReleasePackage` (`US-122`).
3. Duplicate filename and partial failure handling (skip + error list vs reject whole archive), plus total `MAX_UPLOAD_MB_ZIP` limit.

## Provisional requirements (do not build until OQ-19 is decided)
- Accept `.zip` up to `MAX_UPLOAD_MB_ZIP` on `POST /api/files/bulk-upload/`; extract supported files, skip unsupported entries, and return a created/skipped summary.

## Acceptance criteria
To be finalised after `OQ-19`.

## Out of scope
Packages (US-122).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-039-01 | integration | ZIP with 2 PDFs + 1 txt | finalised after `OQ-19` |

## Agent hints
- Status is DECISION-NEEDED (`OQ-19`): stop and ask the product owner before implementing.

## Dependencies
US-030; `OQ-19`.

## Context pack
- this story; `plan/04-open-questions/open-questions.md` (`OQ-19`)
