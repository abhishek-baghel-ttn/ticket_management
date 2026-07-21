# PR Description

## Summary

Full-stack Support Ticket Management System built incrementally across five milestones (M1–M5) plus post-submission CSV export bug fixes. Django 5.2 + DRF backend, MySQL persistence, server-rendered frontend with TailwindCSS and Alpine.js, JWT authentication, and role-based access control.

## Features Implemented

- JWT login with seeded users (requestor, agent, admin)
- Ticket CRUD with role-scoped visibility
- Status state machine with backend enforcement and UI feedback
- Comment CRUD nested under tickets
- Filter by status/priority and search by title/description
- CSV export of visible tickets
- Soft delete (archive) with audit fields
- OpenAPI schema and Swagger UI
- Docker-based local development

## Technical Changes

- Layered architecture: models → selectors → services → serializers → views
- Custom `User` model with three roles and permission helpers
- `SystemBaseModel` with `archive_status` soft delete
- DRF ViewSets with django-filter and SearchFilter
- Custom exception handler for consistent API errors
- WhiteNoise for static file serving in Docker/Gunicorn
- TailwindCSS build pipeline integrated into Docker

## Database Changes

- `users` app: custom User model with role field
- `tickets` app: Ticket (title, description, priority, status, assigned_to) and Comment models
- Migrations: `users/0001_initial`, `users/0002_alter_user_managers`, `tickets/0001_initial`, `tickets/0002_initial`
- Seed data: `fixtures/users.json`, `seed_users` management command

## Testing Done

- 105 tests passing (`make test`)
- Lint clean (`make lint`)
- State-machine integration tests: valid transitions succeed, invalid transitions return 400
- API tests: JWT auth, CRUD, comments, filters, search, CSV export, permissions
- Unit tests: serializers, services, selectors, exception handler
- Frontend URL smoke tests for all page routes

## Known Limitations

- No user registration or user-management UI (by design — seeded users only)
- Role detection in frontend uses seed email map, not a `/me` API endpoint
- No Alpine.js browser E2E tests (smoke tests only)
- CSV export formatting is sentence case, not camelCase (per revised requirement)

## Future Improvements

- Add `/me` endpoint for cleaner role detection in the frontend
- Browser E2E tests for Alpine.js interaction flows
- Raise CI test coverage threshold
- Merge `bugs` branch CSV fixes to `main` if not already merged at review time
