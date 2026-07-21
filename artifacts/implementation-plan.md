# Implementation Plan

## Overview

Incremental milestone delivery for the support ticket management system. Five milestones (M1–M5), each on a feature branch, reviewed and merged via pull request to `main`.

## Task Breakdown

### M1 — Scaffolding (Done)

- [x] Project structure (`src/config/`, `src/apps/`)
- [x] Django project with split settings (base, development, production, test)
- [x] DRF + SimpleJWT + drf-spectacular configuration
- [x] pytest, Ruff, Black, isort, pre-commit
- [x] Docker (Dockerfile + docker-compose.yml)
- [x] Cursor rules and lifecycle skills
- [x] Application docs (`docs/PROJECT.md`, `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`)

### M2 — Data Layer (Done)

- [x] `apps.core` with `SystemBaseModel`
- [x] Custom `User` model (requestor, agent, admin)
- [x] `Ticket` and `Comment` models
- [x] Role permission helpers
- [x] Migrations
- [x] `fixtures/users.json` and `seed_users` command
- [x] Model and permission tests

### M3 — Backend API (Done)

- [x] JWT auth endpoints
- [x] Ticket CRUD + filters + search
- [x] Comment CRUD (nested under tickets)
- [x] Status state machine
- [x] CSV export
- [x] DRF permission classes using role helpers

### M4 — Frontend (Done)

- [x] TailwindCSS build pipeline
- [x] Alpine.js client modules (api, auth, app)
- [x] Login, dashboard, create, detail, edit templates
- [x] Reusable UI components and error states
- [x] WhiteNoise static serving for Docker/Gunicorn

### M5 — Testing (Done)

- [x] State-machine integration tests (valid + invalid transitions)
- [x] Serializer, service, selector, permission unit tests
- [x] API integration tests (CRUD, auth, CSV, comments)
- [x] Exception handler tests
- [x] Frontend URL smoke tests

### Post-M5 — Bug fixes (Done, `bugs` branch)

- [x] CSV export visibility aligned with dashboard scoping
- [x] CSV headers and values formatted in sentence case

## Milestones

| Milestone | Scope | Status |
|-----------|-------|--------|
| M1 | Scaffolding | Done |
| M2 | Data layer | Done |
| M3 | Backend API | Done |
| M4 | Frontend | Done |
| M5 | Testing | Done |

## AI Usage Plan

Use lifecycle skills per activity; log sessions in `artifacts/ai-prompts/`. One milestone per branch. Run `make lint` and `make test` before every commit. Code-review-and-commit skill before merging to `main`.

## Risks

- Role enforcement gaps between helpers and API layer
- Custom user migration on dirty local databases
- Static assets 404 in Docker due to volume mounts overwriting built CSS
- CSV export scoping mismatch between list view and export endpoint

## Mitigation

- Permission helper unit tests in M2; API permission tests in M3/M5
- Document clean DB reset for local dev (`database/setup-notes.md`)
- Multi-stage Dockerfile + CSS rebuild on container start; WhiteNoise for static serving
- Align export selector with `tickets_visible_to_user` (bugs branch fix)
