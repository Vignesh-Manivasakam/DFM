# US-120 Share a file with teammates
Epic: EPIC-13 Sharing and containers / Product: both / Status: BLOCKED-BY-DATA
Suggested model tier: small-ok — standard access-list CRUD, once the contract is known
Size: M

## Story
As a file owner, I want to give specific teammates access to a file in my personal drive, so that they can review it without moving it to the team drive.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Drawing has `access_list` (1 entry, the owner) and `past_reviewers` | EV `authenticated_drawing_detail.json` | OBSERVED (field names only) | High for existence, Unknown for shape |
| Per-user role on a file: `my_role: "owner"` | EV drawings list (draft row), E §2.5 | OBSERVED | Medium |
| Drives expose `role`, `external`, `externals` | EV query cache `drives` | OBSERVED | Medium |
| "Shared" entry in the left rail; `shared_with_me` lists for drawings, packages, binders, documents | EV screenshot `authenticated_team_view.png`; EV perf entries `/api/drawings/shared_with_me/` | OBSERVED (empty lists only) | Medium |
| Share dialog options, roles that can be granted, notifications | none | UNKNOWN | — |

## Detailed requirements
Not specifiable yet. Known constraints that the final story must keep:
- Only users in the same team can be added (ASSUMED until OQ-08 is answered; aligns with architecture §3 rule 5).
- Access does not bypass team scoping: a user outside the team gets 404 [architecture.md §3].
- A "Shared" view lists files shared with the current user [OBSERVED rail item; contents unknown].

## Capture steps (gap G10, from `docs/replica-plan.md` §5.1)
1. Open `bracket-weldment` in the viewer. Click the "add person" icon next to "Reviewers" (seen in `authenticated_drawing_viewer_detailed.png`). Screenshot every option in the dialog.
2. Start a HAR (DevTools → Network → Preserve log, Fetch/XHR). Add a person by email if the trial allows it, change their role, remove them. Save the HAR as `G10-share-dialog.har`.
3. Reload the drawing; copy the full `GET /api/drawings/{id}/` response. Note the shape of `access_list` entries.
4. Open the left-rail "Shared" item. Screenshot the empty state and save its HAR.
5. Move a file between "My drive" and the team drive (if possible). Record the request.
6. Redact cookies and CSRF headers before saving to `evidence/captures/G10/`.

## Acceptance criteria
To be written when unblocked. Must include: owner adds a teammate → teammate sees the file under Shared; non-teammate email → validation error; teammate without access → 404.

## Out of scope
Link sharing and guests (US-121). Folder-level sharing (unknown; separate story if captured).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-120-01 | integration | (placeholder) owner shares file with teammate | teammate can GET the file |
| TC-120-02 | integration | (placeholder) user from another team requests the file | 404 |

## Agent hints
- Do not implement. Status is BLOCKED-BY-DATA. Stop and report.

## Dependencies
- Stories: US-032
- Data or decisions: capture G10; OQ-08 (whether guests exist affects the roles)

## Context pack
- this story file
- plan/01-architecture/data-model.md (Drawing, Drive)
- docs/replica-plan.md §5.0 and §5.1 G10
