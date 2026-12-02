# ==============================================================================
# DFM Engineering Review Platform - Root Makefile
# Aligned directly with CLAUDE.md §5 Commands
# ==============================================================================

.DEFAULT_GOAL := check

.PHONY: all test test-backend test-frontend test-e2e e2e lint lint-backend lint-frontend \
        format format-backend format-frontend typecheck check migration-check \
        install services up down clean

# ------------------------------------------------------------------------------
# Test Targets (CLAUDE.md §5: Backend tests & Frontend tests)
# ------------------------------------------------------------------------------
test-backend:
	cd backend && uv run pytest -q

test-frontend:
	cd frontend && npm run test

test-e2e:
	cd frontend && npm run e2e

e2e: test-e2e

test: test-backend test-frontend

# ------------------------------------------------------------------------------
# Lint Targets (CLAUDE.md §5: Lint / types)
# ------------------------------------------------------------------------------
lint-backend:
	cd backend && uv run ruff check . && uv run ruff format --check .

lint-frontend:
	cd frontend && npm run lint

lint: lint-backend lint-frontend

# ------------------------------------------------------------------------------
# Format Targets
# ------------------------------------------------------------------------------
format-backend:
	cd backend && uv run ruff format . && uv run ruff check --fix .

format-frontend:
	cd frontend && npm run format

format: format-backend format-frontend

# ------------------------------------------------------------------------------
# Typecheck Targets (CLAUDE.md §5: Lint / types)
# ------------------------------------------------------------------------------
typecheck:
	cd frontend && npm run typecheck

# ------------------------------------------------------------------------------
# Migration Check Target (CLAUDE.md §5: Migration check)
# ------------------------------------------------------------------------------
migration-check:
	cd backend && uv run python manage.py makemigrations --check --dry-run

# ------------------------------------------------------------------------------
# Unified Check Target (lint + typecheck + migration-check + test)
# ------------------------------------------------------------------------------
check: lint typecheck migration-check test

# ------------------------------------------------------------------------------
# Installation & Local Services Helpers (CLAUDE.md §5)
# ------------------------------------------------------------------------------
install:
	cd backend && uv sync
	cd frontend && npm ci

services:
	docker compose up -d db redis

up: services

down:
	docker compose down
