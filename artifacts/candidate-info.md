# Candidate Information

Name: Abhishek Baghel
Role: Senior Software Engineer
Primary Technology Stack: Python, Django, DRF, Alpine.js, TailwindCSS.

Primary AI Tool Used: Cursor
Project Option Selected: Support Ticket Management System

Assessment Start Date: 13/07/2026
Submission Date: 21/07/2026

## Project Summary

A small internal tool where support staff log in, create tickets, assign them, add comments, change status through a strict workflow, and export their own tickets as CSV. Users are pre-seeded — there is no registration or user-management UI.

## Tools Used

| Tool | Purpose |
|------|---------|
| Cursor IDE | Primary AI assistant for planning, design, implementation, testing, debugging, and code review |
| Python 3.13 / Django 5.2 | Backend framework |
| Django REST Framework + SimpleJWT | REST API and JWT authentication |
| MySQL 8.4 | Production database |
| TailwindCSS + Alpine.js | Frontend styling and interactivity |
| pytest + pytest-django | Test suite |
| Ruff, Black, isort, pre-commit | Linting and formatting |
| Docker + docker-compose | Containerised local development |
| drf-spectacular | OpenAPI schema and Swagger UI |
| Git + GitHub | Version control and pull requests |

## Setup Summary

1. Clone the repository and copy `.env.example` to `.env`.
2. **Local:** create a virtualenv, `pip install -r requirements-dev.txt`, run `python manage.py migrate` and `python manage.py seed_users`, build CSS with `npm install && npm run build:css`, then `python manage.py runserver`.
3. **Docker:** `docker compose up --build` — app available at `http://localhost:8002/`.
4. Log in with seeded credentials (e.g. `requestor@example.com` / `changeme123`).
5. Run `make test` and `make lint` to verify the project.
