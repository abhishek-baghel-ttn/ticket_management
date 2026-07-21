# Project Overview

## Goals

Build a support ticket management application for internal users to create, track, comment on, filter, and progress tickets through a defined lifecycle.

## Business Context

A small internal tool where support staff log in, create tickets, assign them, add comments, change status through a strict workflow, and export their own tickets as CSV. Users are pre-seeded — there is no registration or user-management UI.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.13, Django 5.2 LTS |
| API | Django REST Framework, SimpleJWT |
| Database | MySQL 8.4 |
| Frontend | Django Templates, TailwindCSS, Alpine.js |
| Testing | pytest, pytest-django |
| Code Quality | Ruff, Black, isort, pre-commit |
| Containerization | Docker, docker-compose |

## Core Entities

All Python code uses **snake_case** naming (Django convention). PDF field names are mapped below.

| Entity | Fields |
|--------|--------|
| **User** | `id`, `name`, `email`, `role` (`requestor`, `agent`, `admin`) — seeded via fixture or management command |
| **Ticket** | `id`, `title`, `description`, `priority`, `status`, `assigned_to`, `created_by`, `created_at`, `updated_at` |
| **Comment** | `id`, `ticket`, `message`, `created_by`, `created_at` |

## Core Features

- [x] Login with JWT (seeded users only — no registration UI)
- [x] Create a ticket (authenticated)
- [x] List tickets with filter (status, priority)
- [x] View ticket detail with comments
- [x] Update ticket fields (title, description, priority, assignee)
- [x] Change ticket status through enforced state machine
- [x] Add comments to a ticket
- [x] Export authenticated user's own tickets as CSV
- [x] Backend validation with meaningful UI error states
- [x] Data persists across restarts (MySQL)
- [x] State-machine integration tests

## Folder Structure

```
ticket_management/
├── manage.py
├── pyproject.toml
├── requirements.txt
├── docker-compose.yml
├── conftest.py
├── artifacts/             # Lifecycle docs, prompt history, submission artifacts
│   ├── ai-prompts/        # Prompt history by activity
│   └── tool-specific/     # Cursor workflow notes
├── database/              # Setup notes and seed data references
├── fixtures/              # Django fixtures
├── docs/                  # Application architecture and decisions
├── .cursor/
│   ├── rules/             # Coding conventions (always/glob-scoped)
│   └── skills/            # Lifecycle workflow skills
└── src/
    ├── config/
    │   ├── settings/      # Split settings (base, dev, prod, test)
    │   ├── urls.py
    │   ├── wsgi.py
    │   ├── asgi.py
    │   └── exceptions.py  # Consistent API error format
    ├── apps/
    │   ├── users/         # Seeded user model, JWT login
    │   └── tickets/       # Tickets, comments, status machine, CSV export
    ├── static/
    └── templates/
```

## App File Conventions

Each app follows a layered architecture:

| File | Responsibility |
|------|---------------|
| `models.py` | Database schema only |
| `selectors.py` | Read/query logic |
| `services.py` | Business logic and writes |
| `serializers.py` | Validation and serialization |
| `views.py` | Thin orchestration |
| `permissions.py` | Access control |
| `filters.py` | Query filtering |
| `urls.py` | URL routing |
| `tests/` | pytest tests |

## Development Workflow

1. Work incrementally by milestone.
2. Explain approach before implementing.
3. Run `make lint` and `make test` before committing.
4. Use pre-commit hooks: `pre-commit install`.
5. Update `docs/PROJECT_STATUS.md` after significant changes.
6. Log prompt sessions in `artifacts/ai-prompts/`.
7. Keep commits small and logical.

## Implementation Milestones

| Milestone | Scope |
|-----------|-------|
| M1 — Scaffolding | Project structure, tooling, Docker, docs |
| M2 — Data layer | User, Ticket, Comment models; migrations; seed command |
| M3 — Backend API | JWT login, CRUD, comments, status machine, filter, CSV export |
| M4 — Frontend | Templates, login page, error states, Alpine.js + JWT |
| M5 — Testing | State-machine integration tests, API tests |

## Local Setup

See [README.md](../README.md) for setup instructions.

## Environment Variables

Copy `.env.example` to `.env` and configure:

- `DJANGO_SECRET_KEY` — required in production
- `DB_*` — MySQL connection settings
- `JWT_*` — token lifetime settings
