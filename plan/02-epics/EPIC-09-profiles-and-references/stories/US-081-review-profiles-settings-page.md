# US-081 Review profiles settings page
Epic: EPIC-09 Profiles and references / Product: both / Status: READY
Suggested model tier: small-ok — list, editor and drag-free reordering.
Size: M

## Story
As a team admin, I want a page to manage review profiles for drawings and 3D models, so that I can maintain our review standards.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Page text: "AI Review — Manage review profiles to customize how AI reviews your team's drawings and 3D models"; tabs "Drawings (1) | 3D CAD (0)"; card "General analysis — The general analysis checks your drawing with the default criteria, without custom instructions. DEFAULT"; profile card with name, instructions, "Last updated by V M on Nov 6, 2026, 04:22 PM"; "Create Review Profile"; "Looking for inspiration? Browse AI Review Profiles →" | EV settings Review profiles tab text; screenshot `authenticated_settings_review_profiles_tab.png` | OBSERVED | High |

## Detailed requirements
Route `/settings/review-profiles`.
- Header text (our words): "Review profiles — tell the AI what to focus on for your team's drawings and 3D models."
- Tabs "Drawings (n)" and "3D CAD (n)" (counts from the list).
- First card (not editable): "Standard Review" with "Default" badge and the explanation "Reviews uploaded files against baseline manufacturing dimensions, tolerances, materials, surface finishes, and completeness rules."
- Profile cards in `position` order: name, instructions (first 6 lines, "Show more"), "Last updated by <name> on <date time>", menu: Edit, Move up, Move down, Delete (confirm).
- "Create profile" button opens an editor drawer: Name, Instructions textarea with live counter "n / 5000", Save/Cancel; errors inline. A secondary button "Draft with AI" opens the wizard (US-083) — hidden until US-083 is done.
- Link "Browse starter profiles" only when US-082 exists.
- States: loading skeleton, empty tab "No profiles yet", error with retry. Limit reached → Create button disabled with tooltip.
- billing_admin sees the page read-only? No — the API returns 403; show "You don't have access to review profiles." [follows US-021 table].

## Acceptance criteria
1. Tabs show the right counts and only that kind's profiles.
2. Creating a profile adds a card at the end of the current tab.
3. The counter turns red above 5000 and Save is disabled.
4. Move up/down calls reorder and the order persists after reload.
5. Delete asks for confirmation and removes the card.

## Out of scope
Wizard (US-083); starter library (US-082); attaching references (US-084 adds a selector to the editor).

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-081-01 | component | MSW list (1 drawing, 0 cad) | "Drawings (1)", "3D CAD (0)" |
| TC-081-02 | component | create flow (MSW 201) | card appended |
| TC-081-03 | component | 5001 chars | counter red, Save disabled |
| TC-081-04 | component | Move down | reorder request with swapped ids |
| TC-081-05 | component | MSW 403 | access message |
| TC-081-06 | e2e | create, reload | profile persists |

## Agent hints
1. Component tests in `features/settings/ReviewProfilesPage.test.tsx`.
- Files: frontend/src/api/useReviewProfiles.ts, src/features/settings/ReviewProfilesPage.tsx, ProfileEditor.tsx, strings.ts, routes.tsx.
- Verify: `cd frontend && npm run test -- src/features/settings`.

## Dependencies
US-080, US-013.

## Context pack
- this story; frontend/src/features/settings/TeamPage.tsx (pattern); backend/profiles/serializers.py (shape)
