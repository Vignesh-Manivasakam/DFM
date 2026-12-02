# US-121 Link sharing and guest view
Epic: EPIC-13 Sharing and containers / Product: both / Status: OUT-OF-SCOPE (D-30 - employees only in v1; no guest access)
Suggested model tier: frontier-recommended — public access paths are security-sensitive
Size: M

## Story
As a file owner, I want to turn on a share link for a file, so that people without an account can view it.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Every drawing has a `share_token` (uuid) | P3 §2.1; EV drawing detail | OBSERVED | High |
| `link_sharing_enabled: false` by default | EV drawing detail | OBSERVED | High |
| Binder guest endpoint `GET /api/binders/{id}/shared/?token=` | P2 §2.9 | OBSERVED (bundle only) | Low |
| "Free guest reviewers" are a selling point | P1 §2.11 | OBSERVED (pricing page) | Medium |
| What a guest can see or do | none | UNKNOWN | — |

## Decision needed: OQ-08
| Option | Effect on this story |
|---|---|
| (a) employees only (provisional default) | Story is cancelled. Keep `share_token` and `link_sharing_enabled` columns unused. |
| (b) view-only guest links | Public read endpoint keyed by token; viewer in read-only mode; no comments. |
| (c) guest commenting | Also needs guest identity (name/email), rate limits, a security review. Split into two stories. |

## Capture steps (gap G10, only if option b or c is chosen)
1. Open the share dialog on a drawing; turn on link sharing. Save the HAR (`G10-link-on.har`) and screenshot.
2. Copy the link. Open it in a private window (not logged in). Screenshot what the guest sees. Try to comment, resolve, run a review and download. Save the HAR including any 401/403 bodies.
3. Turn link sharing off. Reload the private window. Screenshot the revoked state; save the HAR.

## Detailed requirements
Written after the decision. Fixed constraints: a token is never accepted for any team-internal endpoint [ASSUMED, security]; disabling sharing invalidates the link immediately [ASSUMED].

## Acceptance criteria
To be written after the decision.

## Out of scope
Supplier portals, packages shared externally.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-121-01 | integration | (placeholder) link disabled, request with token | 404 |

## Agent hints
- Do not implement. Status is DECISION-NEEDED. Stop and report.

## Dependencies
- Stories: US-120
- Data or decisions: OQ-08; capture G10 (link parts)

## Context pack
- this story file
- plan/04-open-questions/open-questions.md (OQ-08)
