# Project Status

> Keep this file updated after each significant milestone.

## Project Summary

Support ticket management system built with Django 5.2, DRF, JWT (SimpleJWT), MySQL, and a server-rendered frontend (TailwindCSS + Alpine.js). Users are seeded and must log in. Follows layered architecture: models → selectors → services → serializers → views.

## Current Architecture

- **Settings**: Split into `base`, `development`, `production`, `test`
- **Apps**: `core` (shared base model), `users`, `tickets`
- **Auth**: JWT via SimpleJWT; seeded users; login required; no registration UI
- **Roles**: `requestor`, `agent`, `admin` — permission checks in `permissions.py`, ticket queries in `tickets/selectors.py`
- **API**: DRF with pagination, filtering, OpenAPI schema
- **Naming**: snake_case throughout Python and API JSON
- **Error handling**: Custom exception handler in `config/exceptions.py`
- **Testing**: pytest with SQLite in-memory for test runs

## Conventions

- Python type hints on all functions
- snake_case for models, fields, API keys, and variables
- Business logic in `services.py`, reads in `selectors.py`
- Thin views — orchestration only
- Migrations via `manage.py makemigrations`
- Environment variables via `.env` (python-dotenv)

## Current Progress

### M1 — Scaffolding ✅

- [x] Project structure (`src/config/`, `src/apps/`)
- [x] Django project with split settings
- [x] DRF + SimpleJWT + drf-spectacular configuration
- [x] pytest, Ruff, Black, isort, pre-commit
- [x] Docker (Dockerfile + docker-compose.yml)
- [x] Documentation aligned to domain spec (PROJECT, ARCHITECTURE, DECISIONS)
- [x] App shells (`users`, `tickets`) with placeholder tests

### M2 — Data Layer ✅

- [x] `SystemBaseModel` with audit fields and `archive_status` soft delete
- [x] Custom User model (`name`, `email`, `role`: requestor/agent/admin)
- [x] Ticket model (`title`, `description`, `priority`, `status`, `assigned_to`)
- [x] Comment model (`ticket`, `message`)
- [x] Role permission helpers (`apps/users/permissions.py`)
- [x] Database migrations
- [x] Seed users fixture and `seed_users` management command

### M3 — Backend API ✅

- [x] JWT login and refresh endpoints
- [x] Ticket CRUD with filtering (status, priority) and search
- [x] Comment CRUD (nested under tickets)
- [x] Status state machine service
- [x] CSV export endpoint
- [x] Role-based permissions wired in DRF

### M4 — Frontend ✅

- [x] TailwindCSS setup (`package.json`, `tailwind.config.js`, `make build-css`)
- [x] Login page (JWT token acquisition via `/api/v1/auth/token/`)
- [x] Ticket list (dashboard), detail, create/edit templates
- [x] Alpine.js interactivity with Bearer token (`api.js`, `auth.js`, `app.js`)
- [x] Reusable UI components (badges, cards, modals, empty/loading states)
- [x] Meaningful UI error states, toasts, and role-aware action visibility

### M5 — Testing ✅

- [x] State-machine integration tests (valid + invalid transitions)
- [x] API tests (CRUD, comments, auth, CSV export)
- [x] Serializer validation unit tests
- [x] Service layer unit tests (ticket/comment CRUD, archive, assign)
- [x] Selector and permission unit tests
- [x] Exception handler tests
- [x] Frontend URL smoke tests

## Next Tasks

1. Optional: add E2E browser tests for Alpine.js flows
2. Optional: raise test coverage threshold in CI
