# US-094 Email notification on new review
Epic: EPIC-10 Review and checklists / Product: both / Status: BLOCKED-BY-DATA (G13)
Suggested model tier: small-ok — Django email once content and triggers are known.
Size: S

## Story
As a file owner, I want an email when a new review is posted on my file, so that I can react without watching the app.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| User preference `email_on_new_review: true` | EV `me` payload | OBSERVED | High |
| Which events send emails, to whom, and the content | — | Unknown | — |
| Organisation mail server | — | Unknown (OQ-03) | — |

## What is missing
Triggers (AI review done? human decision? reply?), recipients (owner, uploader, watchers?), email text and links.

## Capture steps (product owner, manual)
1. Make sure "email on new review" is on in the vendor profile settings; screenshot the setting (`G13-profile-email-setting.png`).
2. Run an AI review on your drawing; check your inbox for 10 minutes; save any email as PDF (`G13-email-ai-review.pdf`).
3. With a second account (if possible), post a human review decision on your drawing; save any email.
4. Reply to a comment from the second account; save any email.
5. Note sender name, subject line pattern, and where the email's links go (don't click unsubscribe links).

## Provisional requirements (do not build until captured)
- On a new ReviewDecision (human or AI), email the drawing's creator if `email_on_new_review` is true, via Django's email backend configured from env (`EMAIL_HOST`, ...); console backend in dev.

## Acceptance criteria
To be written after capture.

## Out of scope
In-app notification inbox; digests.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-094-01 | integration | new decision with preference on | defined after capture (Django `mail.outbox`) |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-090; capture G13; mail server details (OQ-03).

## Context pack
- this story; docs/replica-plan.md §5 (G13)
