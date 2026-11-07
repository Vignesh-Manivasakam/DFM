# US-039 ZIP bulk upload
Epic: EPIC-04 File library / Product: both / Status: BLOCKED-BY-DATA (G4)
Suggested model tier: small-ok — once behaviour is known.
Size: M

## Story
As an engineer, I want to upload a ZIP of drawings, so that a whole release lands in one step.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `POST /api/drawings/upload-zip/` multipart file | P2 §2.2 | OBSERVED (bundle path) | Medium |
| ZIP unpacked "into discrete drawings or packages" | P1 §2.2 | OBSERVED (docs, vague) | Low |
| How files are named, foldered, which types are accepted, how errors are reported | — | Unknown | — |

## What is missing
Whether the ZIP creates separate files, a package, or a folder; handling of nested folders, unsupported entries and duplicates; response shape; limits.

## Capture steps (product owner, manual; protocol in docs/replica-plan.md §5.0)
1. Make a ZIP with: two small PDFs, one DXF, one `.txt`, and a subfolder containing one PDF.
2. In the vendor file list, upload the ZIP (drag onto the list). Record a HAR from drop until the list refreshes. Save as `G04-zip-upload.har`.
3. Screenshot the progress, result toast/dialog and the resulting list (and folders, if any).
4. Copy the request and response body of the zip upload call into `notes.md`.
5. Repeat with a ZIP containing a PDF that has the same name as an existing file; screenshot what happens.

## Provisional requirements (do not build until captured)
- Accept `.zip` up to a configurable size; create one Drawing per supported entry in the current folder; skip others and report them.

## Acceptance criteria
To be written after capture.

## Out of scope
Packages (US-122).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-039-01 | integration | ZIP with 2 PDFs + 1 txt | defined after capture |

## Agent hints
- Status is BLOCKED-BY-DATA: stop and report. Do not implement.

## Dependencies
US-030; capture G4.

## Context pack
- this story; docs/replica-plan.md §5 (G4)
