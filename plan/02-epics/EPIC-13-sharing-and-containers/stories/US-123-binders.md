# US-123 Binders (multi-sheet sets)
Epic: EPIC-13 Sharing and containers / Product: A / Status: BLOCKED-BY-DATA
Suggested model tier: frontier-recommended — PDF splitting plus per-sheet review state touches several apps
Size: M

## Story
As an engineer, I want a PDF drawing set of more than 10 pages to become a binder of individual sheets, so that each sheet can be reviewed and signed off separately.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| PDFs with more than 10 pages are split into independent sheets with individual sign-offs; 10 pages or fewer stay one drawing | P1 §2.3 (help page `/en/help/binders/`) | OBSERVED (docs) | Medium |
| Light review costs 2 credits per sheet in drawing sets | P1 §2.11; P2 §2.9 | OBSERVED (docs, bundle) | Medium |
| ReviewFile fields `binder_id`, `binder_name`, `binder_revision_id`, `sheet_number` | EV drawing detail | OBSERVED (null values) | High for existence |
| Binder endpoints (list, detail, revisions, start-ai-review, export, sharing) | P2 §2.9 | OBSERVED (bundle only) | Low |
| Route `/binders/:id`; `binders` query keys in the file list | E §1.2; EV query cache | OBSERVED | Medium |

## Detailed requirements
Not specifiable yet. Unknowns: how sheets are named, how the split is presented, the binder detail UI, how a new binder revision maps sheets, and what the binder export contains.

## Capture steps (gaps G4 step 4 and G11, from `docs/replica-plan.md` §5.1)
1. Prepare a non-confidential 12-page PDF.
2. Start a HAR. Upload it from the file list. Save as `G4-binder-upload.har`. Note whether a binder is created and how many drawings appear.
3. Open the binder (`/binders/:id`). Screenshot the sheet list, a single sheet view and any sign-off controls.
4. If credits allow, start a review on the binder and record the depth options and credits charged.
5. Upload a second revision of the 12-page PDF to the binder. Record how sheets are matched.
6. Trigger the binder export and save the downloaded file and request.
7. Redact and save to `evidence/captures/G11-binders/`.

## Acceptance criteria
To be written when unblocked. Must cover: 10-page PDF stays one drawing; 11-page PDF becomes a binder of 11 sheets.

## Out of scope
Light review itself (US-077). Binder sharing (US-120/121).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-123-01 | integration | (placeholder) upload 10-page PDF | one ReviewFile, no binder |
| TC-123-02 | integration | (placeholder) upload 11-page PDF | binder with 11 sheets |

## Agent hints
- Do not implement. Status is BLOCKED-BY-DATA. Stop and report.

## Dependencies
- Stories: US-032
- Data or decisions: captures G4 step 4 and G11 (binders); OQ-16 (light depth)

## Context pack
- this story file
- plan/01-architecture/data-model.md (ReviewFile)
