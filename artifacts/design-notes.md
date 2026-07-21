# Design Notes

## Architecture Overview

Frontend: Django Templates + TailwindCSS + Alpine.js
Backend: Django 5.2 + DRF + SimpleJWT
Database: MySQL 8.4

Three Django apps: `core` (shared base model), `users` (auth, roles), `tickets` (domain). Request flow: URL → thin view → serializer (validation) → service (writes/rules) → selector (reads) → model. See `docs/ARCHITECTURE.md` for full diagrams.

## Frontend Design

- Server-rendered Django templates for page structure (login, dashboard, create, detail, edit)
- Alpine.js components in `src/static/js/` for interactivity (API calls, filters, toasts)
- JWT stored client-side; `Authorization: Bearer` on all API requests
- Reusable template components: badges, cards, modals, empty/loading states
- Role-aware UI: action buttons hidden based on seed email → role map (no `/me` endpoint)
- TailwindCSS built via `npm run build:css`; served through WhiteNoise in production/Docker

## Backend Design

- DRF ViewSets for tickets and nested comments
- `TicketFilter` (django-filter): status, priority; DRF `SearchFilter` on title/description
- Status transitions via dedicated `transition` action calling `ticket_transition` service
- `InvalidTransitionError` raised in service layer, mapped to 400 by exception handler
- Permission classes delegate to `apps/users/permissions.py` helpers
- CSV export as `@action(detail=False)` on TicketViewSet
- Custom exception handler in `config/exceptions.py` for consistent error envelope

## Database Design

- `SystemBaseModel` (abstract): `created_at`, `updated_at`, `created_by`, `updated_by`, `archive_status`
- `User`: custom model with `name`, `email`, `role` (requestor/agent/admin)
- `Ticket`: `title`, `description`, `priority`, `status`, `assigned_to` FK, `created_by` FK
- `Comment`: `ticket` FK, `message`, `created_by` FK
- Default manager excludes archived records; `all_objects` includes them
- Migrations in `src/apps/users/migrations/` and `src/apps/tickets/migrations/`
- Seed via `fixtures/users.json` and `python manage.py seed_users`

## Validation Strategy

- Serializers validate field presence, types, and choices (priority, status on create)
- Status changes on update blocked — must use `transition` action
- Service layer enforces state machine, assignment rules, and role checks
- Selectors enforce read scoping (requestor sees own tickets; agent/admin see broader sets)

## Error Handling Strategy

- API: custom exception handler returns `{ "success": false, "errors": { "field": ["message"] } }`
- 401 on missing/invalid JWT → frontend redirects to login
- 400 on validation and invalid transitions → field messages or toast
- 404 when ticket not visible to user (scoped lookup in selector)

## Testing Strategy Link

See [test-strategy.md](test-strategy.md).
