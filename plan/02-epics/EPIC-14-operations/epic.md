# EPIC-14 Operations
Product: both

## Goal
The app can be administered, backed up, deployed in a production-like way on the PC, checked for permission leaks and measured on large files.

## Scope
In: Django operator admin; backup and restore scripts and docs; Docker Compose production profile; a cross-cutting permission test sweep; a large-file performance check.
Out: high availability, monitoring stack, multi-server deployment (OQ-03).

## Stories
| ID | Title | Status |
|---|---|---|
| US-130 | Operator admin | READY |
| US-131 | Backup and restore | READY |
| US-132 | Production-like deployment | READY (PROVISIONAL, OQ-03) |
| US-133 | Security and permission test sweep | READY (run after its dependencies) |
| US-134 | Large-file performance check | READY |

Order: US-130 and US-131 any time after their dependencies; US-132 before the first pilot; US-133 and US-134 before release and again after each epic.

## Exit criteria
- A restore from backup on a clean database gives identical counts and files.
- `docker compose --profile prod up` serves the built SPA and API on one port over HTTPS (self-signed in test).
- The permission sweep passes; performance budgets are recorded in the decisions log.
