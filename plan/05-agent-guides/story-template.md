# Story template

Copy this into `plan/02-epics/EPIC-xx-<name>/stories/US-###-<kebab-name>.md`. Every section is required. Write for a smaller coding model: concrete names, exact paths, exact commands, no "etc.".

Rules for writers:
- Every requirement line ends with a basis tag: `[OBSERVED P3 §2.3]`, `[INFERRED from <what>]` or `[ASSUMED]`.
- Inline the observed payload excerpt the agent needs (a short JSON block), so it doesn't have to open the source reports.
- Test case IDs: `TC-<story number>-<nn>`, e.g. `TC-030-01`. The traceability matrix uses them.
- Size S is about 100 changed lines or fewer, M is about 300 or fewer. Anything bigger must be split.
- Status `BLOCKED-BY-DATA`: list exact capture steps (page, action, what to save) and the gap ID from `plan/03-testing/parity-checklist.md` or `docs/replica-plan.md` §5. Requirements, tests and hints can then be short.
- Status `DECISION-NEEDED`: name the open question (`OQ-xx`) and describe what changes per option.

```markdown
# US-### <title>
Epic: EPIC-xx <name> / Product: A (2D drawing review) | B (3D model review) | both / Status: READY | BLOCKED-BY-DATA | DECISION-NEEDED
Suggested model tier: small-ok | frontier-recommended — <one line why>
Size: S | M

## Story
As a <role>, I want <capability>, so that <outcome>.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| ... | P3 §2.3 / EV file / data-model.md | OBSERVED / INFERRED (from ...) / ASSUMED | High / Medium / Low |

## Detailed requirements
### API
`METHOD /api/path/` — request body, response body (JSON example), status codes, error bodies (`{"detail": "..."}`).
### Data
Models and fields touched, validation rules, migrations.
### UI
Route, components, elements, and the states: empty, loading, error, success.
### Permissions
Who may do what; cross-team access returns 404.

## Acceptance criteria
1. Given ..., when ..., then ...
2. ...

## Out of scope
- ...

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-###-01 | unit / integration / e2e / manual | ... | ... |

## Agent hints
1. Write the tests above first; run them and confirm they fail for the right reason.
2. ... ordered implementation steps ...
- Files to create or change (5 or fewer): ...
- Pattern to copy: ...
- Avoid: ...
- Verify:
  - `cd backend && uv run pytest <app>/tests/<file>.py -q`
  - `cd frontend && npm run test -- <file>`
  - `cd backend && uv run ruff check . && cd ../frontend && npm run lint && npm run typecheck`
- Stop and log a question in `plan/04-open-questions/open-questions.md` if: ...

## Dependencies
- Stories: US-###, ...
- Data or decisions: none | capture Gxx | OQ-xx

## Context pack
- this story file
- plan/01-architecture/architecture.md §<n>
- plan/01-architecture/data-model.md (entity <name>)
- <existing code files to copy from>
```
