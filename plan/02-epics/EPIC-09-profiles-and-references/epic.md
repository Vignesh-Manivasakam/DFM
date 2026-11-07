# EPIC-09 Review profiles and reference library
Product: both (drawing profiles for A, `cad` profiles for B)

## Goal
Teams describe what the AI should focus on (review profiles, up to 5000 characters, separate for drawings and 3D CAD), draft them with an AI wizard, upload reference PDFs, and choose a profile when starting a review.

## Scope
In: profile model and CRUD API; settings page with Drawings / 3D CAD tabs; drafting wizard; reference library upload/list/delete; profile picker in the run dialog.
Out: vendor starter texts until OQ-10; reference citations until G5 is captured; Autodraft profiles (EPIC-16).

## Stories (build order)
| ID | Title | Status |
|---|---|---|
| US-080 | Review profile model and CRUD API | READY |
| US-081 | Review profiles settings page | READY |
| US-082 | Starter profile library | DECISION-NEEDED (OQ-10) |
| US-083 | Profile drafting wizard | READY |
| US-084 | Reference library: upload, list, delete PDFs | READY |
| US-085 | Use reference documents in reviews with citations | BLOCKED-BY-DATA (G5) |
| US-086 | Profile picker in the run dialog | READY |

## Exit criteria
- An admin creates a drawing profile via the wizard, a member selects it in the run dialog, and the run's `review_profile_name` and prompt include it (fake provider spy).
- Limits enforced: 5000 characters, 100 profiles per team, 50 MB per reference PDF.

## Runnable milestone
Settings → Review profiles works end to end, and reviews use the chosen profile.
