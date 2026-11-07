# US-132 Production-like deployment
Epic: EPIC-14 Operations / Product: both / Status: READY (PROVISIONAL: OQ-03)
Suggested model tier: frontier-recommended — container, proxy, TLS and Celery settings interact.
Size: M

## Story
As an operator, I want to start the whole app with one command on the PC, so that colleagues can use it over the network.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Single PC, Docker Compose | DR-14 | PROVISIONAL (OQ-03) | — |
| GPU access for Ollama only if local models are used | hardware-and-models.md | plan decision | — |

## Detailed requirements
`docker-compose.yml` profile `prod` adds (dev services `db`, `redis` already exist from US-003):
- `web`: backend image (`backend/Dockerfile`, python:3.12-slim + uv; OCP wheels need `libgl1`, `libxrender1`), `gunicorn config.wsgi -w 4 -b 0.0.0.0:8000 --timeout 600`, `DJANGO_DEBUG=false`, `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` from env, `collectstatic` at start, `migrate` via an entrypoint flag.
- `worker-cpu`: same image, `celery -A config worker -Q cpu -c 2`; `worker-ai`: `-Q ai -c 4`; `worker-gpu`: `-Q gpu -c 1` (only started with profile `gpu`).
- `proxy`: nginx serving the built SPA (`frontend/Dockerfile` multi-stage: `npm ci && npm run build` → nginx), proxying `/api/` and `/ops/` and `/static/` to `web`, `client_max_body_size 520m`, TLS on 443 with certificate files from a mounted folder (`certs/`, provided by IT or self-signed for test), HTTP→HTTPS redirect.
- `ollama` (profile `gpu`): `ollama/ollama` with `deploy.resources.reservations.devices` for the NVIDIA GPU; models volume.
- Volumes: `pgdata`, `media`, `ollama`. Env from `.env` (never baked into images).
- Django prod settings: `SECURE_PROXY_SSL_HEADER`, secure cookies, HSTS off by default (internal certs), `LOG_LEVEL` env.
- `ops/DEPLOY.md`: prerequisites (Docker Desktop + WSL2, NVIDIA driver/Container Toolkit for GPU profile), first start, upgrade (`git pull && docker compose --profile prod build && up -d`), firewall port 443, hostname to share.

## Acceptance criteria
1. `docker compose --profile prod up -d` starts all services; `https://<host>/api/health/` returns ok.
2. The SPA loads at `https://<host>/` and login works (CSRF with HTTPS origin).
3. Uploading a 100 MB STEP through the proxy succeeds.
4. With profile `gpu`, the worker reaches Ollama at `http://ollama:11434`.

## Out of scope
Kubernetes; automatic certificate renewal.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-132-01 | manual | prod up, health check | ok |
| TC-132-02 | manual | Playwright smoke spec with `BASE_URL=https://localhost` (ignore HTTPS errors) | passes |
| TC-132-03 | manual | 100 MB upload | 201 |
| TC-132-04 | manual | `docker compose exec worker-gpu curl ollama:11434/api/tags` | JSON |

## Agent hints
- Files: docker-compose.yml, backend/Dockerfile, frontend/Dockerfile, ops/nginx.conf, ops/DEPLOY.md.
- Avoid: secrets in images; prefork Celery workers on Windows hosts (inside Linux containers prefork is fine).
- Verify: the manual tests above; `cd frontend && BASE_URL=https://localhost npx playwright test e2e/smoke.spec.ts`.
- Stop if: OQ-03 is answered with a non-Docker option — log it and stop.

## Dependencies
US-007, US-004.

## Context pack
- this story; docker-compose.yml; backend/config/settings.py; plan/01-architecture/architecture.md §7
