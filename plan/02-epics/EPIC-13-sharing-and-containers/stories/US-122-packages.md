# US-122 Packages (model + drawings)
Epic: EPIC-13 Sharing and containers / Product: both / Status: BLOCKED-BY-DATA
Suggested model tier: small-ok — list and detail pages once the contract is known
Size: M

## Story
As an engineer, I want to group a 3D model with its drawings into one package with an approval count, so that a part's full release can be reviewed together.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| `GET /api/packages/` list item fields: `id, name, folder_id, file_count, approved_files, can_approve, revision_number, draft_count, decision, created_by, updated_at` | EV `authenticated_packages_state.json` | OBSERVED | High |
| File list row shows "1 file · 0/1 approved · 1 draft" with a stack icon | EV `authenticated_team_view.png` | OBSERVED | High |
| ReviewFile has `package_id`, `package_name`, `package_role` | EV drawing detail | OBSERVED (null values only) | Medium |
| Route `/packages/:id` exists | E §1.2 (router paths) | OBSERVED via report, no raw page capture | Low |
| A STEP upload produced a package containing the model (the user's 3D model sits in package `bb996a12-...`) | E §1.4 | INFERRED (report narrative) | Low |
| Create, publish, supplier review payloads | P2 §2.10 | OBSERVED (bundle) but payloads doubtful | Low |

## Detailed requirements
Not specifiable yet. Unknowns that block: how a package is created (automatically on STEP upload, or by hand), what "approved" means per file, what `decision` values exist, what `package_role` values exist, and how `revision_number` changes.

## Capture steps (gap G11, from `docs/replica-plan.md` §5.1)
1. Open the existing `mounting-bracket` package (`/packages/bb996a12-...`). Screenshot every tab and panel. Save the HAR of the page load (`G11-package-open.har`).
2. Upload a new STEP file from the file list. Record whether a package is created automatically; save the HAR.
3. Add a PDF drawing to the package (look for an add or upload action in the package). Save the HAR.
4. Approve one file (if the button exists). Record the request and the changed `approved_files` and `decision`.
5. Look for "publish" or "new revision". Record what it changes (`revision_number`).
6. Screenshot the empty state of an empty package, if reachable.
7. Redact and save to `evidence/captures/G11-packages/`.

## Acceptance criteria
To be written when unblocked. The list row text "N file(s) · A/N approved · D draft(s)" must match the observed fields.

## Out of scope
Supplier RFQ reviews and quotes (P2 §2.10). External publishing.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-122-01 | unit | (placeholder) package with 2 files, 1 approved | list row shows "2 files · 1/2 approved" |

## Agent hints
- Do not implement. Status is BLOCKED-BY-DATA. Stop and report.

## Dependencies
- Stories: US-032, US-100
- Data or decisions: capture G11 (packages)

## Context pack
- this story file
- plan/01-architecture/data-model.md §3 (out-of-v1 entities)
- evidence/authenticated_packages_state.json
