# Architecture

## Overview

The application follows a layered Django architecture with clear separation of concerns. Business logic never lives in views. All Python identifiers use **snake_case**.

```
Request → URL → View → Serializer (validation)
                    → Service (business logic)
                    → Selector (reads)
                    → Model (schema)
```

## Data Model

```
User 1──* Ticket (created_by)
User 1──* Ticket (assigned_to)
Ticket 1──* Comment
User 1──* Comment (created_by)
```

| Model | Key fields |
|-------|-----------|
| `User` | `name`, `email`, `role` (`requestor`, `agent`, `admin`) |
| `Ticket` | `title`, `description`, `priority`, `status`, `assigned_to`, `created_by` |
| `Comment` | `ticket`, `message`, `created_by` |

## App Responsibilities

### `apps.core`

- `SystemBaseModel` abstract base with audit fields and `archive_status` soft delete

### `apps.users`

- Custom user model (`name`, `email`, `role`: requestor, agent, admin)
- Role permission checks in `permissions.py`; ticket query scoping in `tickets/selectors.py`
- Seeded via management command or fixture — no registration UI
- JWT login endpoint (`/api/v1/auth/token/`) and token refresh
- Email-based authentication

### `apps.tickets`

- Ticket CRUD (authenticated)
- Comment CRUD nested under tickets
- Status state machine enforcement
- Filter by `status` and `priority`
- CSV export of tickets where `created_by` = authenticated user

### `apps.assistant` (C2)

- **RAG** — Chroma + MiniLM ingest (`ingest_knowledge_base`); retrieval in chat
- **Chat API** — `POST /api/v1/assistant/chat/` with conversation memory and summarization
- **LangGraph agent** — routes RAG vs ticket read vs confirmed writes (`agent/`)
- **Ticket tools (in-process)** — `ticket_internal.py` calls selectors/services as the logged-in user (avoids HTTP loopback under Gunicorn)
- **MCP** — `mcp_ticket_server/` stdio tools over HTTP + injected JWT (ADR-022)
- **UI** — React + Vite at `:5173`; Django FAB links from dashboard

```
Chat POST + Bearer JWT
  → chat_turn → LangGraph
       ├─ RAG: retrieve → Gemini (grounded)
       ├─ read: ticket_internal / search / get
       └─ write: prepare → pending_action → confirm → ticket_internal
```

## Authentication (JWT)

Users are seeded in the database. The application requires login before any ticket or comment action.

1. User submits email + password to `/api/v1/auth/token/`.
2. SimpleJWT returns access and refresh tokens.
3. Frontend stores the access token (Alpine.js / JS module).
4. All API requests include `Authorization: Bearer <access_token>`.
5. DRF validates the token via `JWTAuthentication`; unauthenticated requests are rejected.

There is no self-service registration. User accounts are created only through seed data or Django admin (dev).

## Request Lifecycle (API)

1. **URL routing** — `config/urls.py` dispatches to app URLs.
2. **Authentication** — JWT validated by SimpleJWT.
3. **Permission check** — `IsAuthenticated` on all ticket/comment endpoints.
4. **Validation** — Serializer validates incoming data.
5. **Business logic** — Service layer executes domain rules inside transactions.
6. **Data access** — Selectors handle optimized reads; services handle writes.
7. **Response** — Serializer formats output; exception handler wraps errors.

## Request Lifecycle (Template + Alpine.js)

1. Login page collects credentials and calls the JWT token endpoint.
2. Access token stored in client-side JS (memory or sessionStorage).
3. Django renders server-side templates for page structure.
4. Alpine.js handles interactivity and AJAX calls to DRF API endpoints.
5. Each AJAX request attaches the Bearer token.
6. On 401, redirect to login.

## Ticket Status State Machine

```
Open → In Progress → Resolved → Closed
  ↓         ↓
Cancelled  Cancelled
```

All other transitions are rejected in the service layer. Integration tests must prove valid transitions succeed and invalid transitions are rejected.

## Comment Flow

```
POST /api/v1/tickets/{id}/comments/
  → CommentSerializer validation
  → comment_create service (sets created_by from request.user)
  → persist and return
```

## CSV Export Flow

```
GET /api/v1/tickets/export/
  → tickets_for_export (same scope as tickets_visible_to_user)
  → CSV renderer with sentence-case headers and status/priority values
  → file download response
```

## Database

- MySQL with proper foreign keys, constraints, and indexes.
- Migrations generated via `python manage.py makemigrations`.
- Seed data via `python manage.py seed_users` (or fixture load).
- Test environment uses SQLite in-memory for speed.

## API Design

- RESTful endpoints under `/api/v1/`
- JSON field names in snake_case (`assigned_to`, `created_by`)
- JWT Bearer authentication on all protected endpoints
- Paginated list responses (page size: 20)
- Filter by `status` and `priority` on ticket list
- Consistent error format via custom exception handler
- OpenAPI schema at `/api/schema/`, Swagger UI at `/api/docs/`

## Settings Split

| Module | Purpose |
|--------|---------|
| `base.py` | Shared configuration |
| `development.py` | Local dev (DEBUG=True) |
| `production.py` | Production hardening |
| `test.py` | pytest (SQLite in-memory) |
