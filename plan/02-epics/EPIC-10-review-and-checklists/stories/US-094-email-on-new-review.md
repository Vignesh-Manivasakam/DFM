# US-094 Email notification on new review
Epic: EPIC-10 Review and checklists / Product: both / Status: DECISION-NEEDED (OQ-20)
Suggested model tier: small-ok — Django email once OQ-20 product rules are decided.
Size: S

## Story
As a file owner, I want an email when a new review is posted on my file, so that I can react without watching the app.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| User preference `email_on_new_review: true` | EV `me` payload | OBSERVED | High |
| Which events send emails, to whom, and the content | — | Unknown | — |
| Organisation mail server | — | Unknown (OQ-03) | — |

## Decision needed (OQ-20)
See `plan/04-open-questions/open-questions.md` (`OQ-20`) for product decisions required before implementation:
1. Trigger events: human `ReviewDecision`, completed `AIRun`, assigned `ReviewRequest` (`US-091`), and/or `@ai`/teammate reply mention.
2. Recipient rules: `file.created_by` only, thread participants, or requested reviewers.
3. Production SMTP host (`EMAIL_HOST`, `DEFAULT_FROM_EMAIL`).

## Provisional requirements (do not build until OQ-20 is decided)
- On a new `ReviewDecision` (human or AI), email the file's creator if `email_on_new_review` is true, via Django's email backend configured from env (`EMAIL_HOST`, ...); console backend in dev.

## Acceptance criteria
To be finalised after `OQ-20`.

## Out of scope
In-app notification inbox; digests.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-094-01 | integration | new decision with preference on | finalised after `OQ-20` (Django `mail.outbox`) |

## Agent hints
- DECISION-NEEDED (`OQ-20`): stop and ask the product owner before implementing.

## Dependencies
US-090; `OQ-20`.

## Context pack
- this story; `plan/04-open-questions/open-questions.md` (`OQ-20`)
