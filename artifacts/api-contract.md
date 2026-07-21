# API Contract

Base URL: `/api/v1/`

All ticket and comment endpoints require `Authorization: Bearer <access_token>` unless noted.

## Conventions

| Item | Value |
|------|-------|
| Auth | JWT via SimpleJWT |
| Pagination | Page size 20; `?page=` |
| JSON keys | snake_case |
| Soft delete | `DELETE` sets `archive_status=True`; archived records excluded from lists |
| Errors | `{ "success": false, "errors": { "field": ["message"] } }` |
| OpenAPI | `/api/schema/`, Swagger UI at `/api/docs/` |

### Paginated list response

```json
{
  "count": 42,
  "next": "/api/v1/tickets/?page=3",
  "previous": "/api/v1/tickets/?page=1",
  "results": []
}
```

---

## Authentication

### POST /api/v1/auth/token/

Purpose: Obtain JWT access and refresh tokens.

Request:
```json
{ "email": "user@example.com", "password": "..." }
```

Response:
```json
{ "access": "...", "refresh": "..." }
```

### POST /api/v1/auth/token/refresh/

Purpose: Obtain a new access token using a valid refresh token.

Request:
```json
{ "refresh": "..." }
```

Response:
```json
{ "access": "..." }
```

---

## Tickets

Implemented as a DRF `ModelViewSet` at `/api/v1/tickets/`. List results are scoped by role (see Permissions).

### GET /api/v1/tickets/

Purpose: List tickets (paginated, filterable, searchable).

Query params:

| Param | Type | Description |
|-------|------|-------------|
| `status` | string | Filter by status (`open`, `in_progress`, `resolved`, `closed`, `cancelled`) |
| `priority` | string | Filter by priority (`low`, `medium`, `high`, `critical`) |
| `search` | string | Case-insensitive match on `title` and `description` |
| `page` | int | Page number |

Response item shape:
```json
{
  "id": 1,
  "title": "VPN not working",
  "description": "...",
  "priority": "medium",
  "status": "open",
  "assigned_to": { "id": 2, "name": "Agent Smith", "email": "agent@example.com" },
  "created_by": { "id": 1, "name": "Requestor", "email": "user@example.com" },
  "created_at": "2026-07-15T10:00:00Z",
  "updated_at": "2026-07-15T10:00:00Z"
}
```

`assigned_to` is `null` when unassigned.

### POST /api/v1/tickets/

Purpose: Create a ticket.

Request:
```json
{
  "title": "VPN not working",
  "description": "Cannot connect since this morning",
  "priority": "medium"
}
```

Notes:
- `status` defaults to `open`; read-only on create.
- `assigned_to` is not set on create; use the assign endpoint (admin).
- `created_by` is set from the authenticated user in the service layer.

Response: `201 Created` with the ticket object.

### GET /api/v1/tickets/{id}/

Purpose: Retrieve a single ticket (includes comment count or nested comments per serializer design).

Response: `200 OK` with the ticket object.

### PATCH /api/v1/tickets/{id}/

Purpose: Partial update of editable fields.

Request (any subset):
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "priority": "high"
}
```

Notes:
- `status` is read-only; use the transition endpoint.
- `assigned_to` is read-only; use the assign endpoint.
- `created_by`, `created_at`, `updated_at` are read-only.

Response: `200 OK` with the updated ticket.

### PUT /api/v1/tickets/{id}/

Purpose: Full update of editable fields (`title`, `description`, `priority`). Same rules as PATCH.

### DELETE /api/v1/tickets/{id}/

Purpose: Soft-delete (archive) a ticket.

Response: `204 No Content`

---

## Ticket lifecycle and assignment

Custom `@action` endpoints on the ticket ViewSet. Business rules enforced in the service layer.

### POST /api/v1/tickets/{id}/transition/

Purpose: Move a ticket to a new status through the defined lifecycle.

Request:
```json
{ "status": "in_progress" }
```

Valid transitions:

| From | Allowed next statuses |
|------|----------------------|
| `open` | `in_progress`, `cancelled` |
| `in_progress` | `resolved`, `cancelled` |
| `resolved` | `closed` |
| `closed` | *(none — terminal)* |
| `cancelled` | *(none — terminal)* |

Response: `200 OK` with the updated ticket.

Error: `400 Bad Request` when the transition is invalid.

```json
{
  "success": false,
  "errors": { "status": ["Cannot transition from open to closed."] }
}
```

### POST /api/v1/tickets/{id}/assign/

Purpose: Assign or reassign a ticket to an agent.

Request:
```json
{ "assigned_to": 2 }
```

Notes:
- Pass `null` to unassign: `{ "assigned_to": null }`.
- `assigned_to` must reference a user with role `agent` or `admin`.
- Admin only (`user_can_reassign_ticket`).

Response: `200 OK` with the updated ticket.

Error: `403 Forbidden` when the caller is not an admin.

---

## Comments

Nested DRF ViewSet at `/api/v1/tickets/{ticket_id}/comments/`.

### GET /api/v1/tickets/{ticket_id}/comments/

Purpose: List comments on a ticket (ordered by `created_at` ascending).

Response item shape:
```json
{
  "id": 1,
  "ticket": 1,
  "message": "Looking into this now.",
  "created_by": { "id": 2, "name": "Agent Smith", "email": "agent@example.com" },
  "created_at": "2026-07-15T11:00:00Z",
  "updated_at": "2026-07-15T11:00:00Z"
}
```

### POST /api/v1/tickets/{ticket_id}/comments/

Purpose: Add a comment to a ticket.

Request:
```json
{ "message": "Looking into this now." }
```

Notes:
- `created_by` is set from the authenticated user in the service layer.
- Caller must have permission to comment on the parent ticket.

Response: `201 Created` with the comment object.

### GET /api/v1/tickets/{ticket_id}/comments/{id}/

Purpose: Retrieve a single comment.

Response: `200 OK` with the comment object.

### PATCH /api/v1/tickets/{ticket_id}/comments/{id}/

Purpose: Update comment message (author or admin only).

Request:
```json
{ "message": "Updated comment text." }
```

Response: `200 OK` with the updated comment.

### DELETE /api/v1/tickets/{ticket_id}/comments/{id}/

Purpose: Soft-delete (archive) a comment.

Response: `204 No Content`

---

## CSV export

### GET /api/v1/tickets/export/

Purpose: Download a CSV of tickets visible to the authenticated user on the dashboard.

Notes:
- Scoped via `tickets_visible_to_user` (requestors: own tickets; agents/admins: all tickets).
- Registered **before** the ticket detail route so `export` is not parsed as an `{id}`.
- Response: `Content-Type: text/csv`, `Content-Disposition: attachment; filename="tickets.csv"`.
- `priority` and `status` values are formatted in sentence case (e.g. `In progress`).

Columns: `Title`, `Description`, `Priority`, `Status`, `Assigned to`, `Created at`, `Updated at`

---

## Validation rules

### Ticket

| Field | Rules |
|-------|-------|
| `title` | Required, max 255 chars |
| `description` | Optional, text |
| `priority` | One of `low`, `medium`, `high`, `critical`; defaults to `medium` |
| `status` | Read-only on create/update; changed via transition endpoint |
| `assigned_to` | Read-only on create/update; changed via assign endpoint |

### Comment

| Field | Rules |
|-------|-------|
| `message` | Required, non-empty text |
| `ticket` | Set from URL; not writable in body |

---

## Permissions

Enforced via DRF permission classes backed by `apps.users.permissions` helpers.

| Action | Requestor | Agent | Admin |
|--------|-----------|-------|-------|
| List / view ticket | Own tickets only | All tickets | All tickets |
| Create ticket | Yes | Yes | Yes |
| Update ticket fields | Own tickets | Assigned tickets | All tickets |
| Transition status | Own tickets | Assigned tickets | All tickets |
| Assign ticket | No | No | Yes |
| Archive ticket | Own tickets | No | All tickets |
| Comment on ticket | Own tickets | Assigned tickets | All tickets |
| Update / archive comment | Own comments | Own comments | All comments |
| CSV export | Dashboard-visible tickets | Dashboard-visible tickets | Dashboard-visible tickets |

---

## Error responses

### Validation (400)

```json
{ "success": false, "errors": { "title": ["This field is required."] } }
```

### Permission denied (403)

```json
{ "success": false, "errors": { "detail": ["You do not have permission to perform this action."] } }
```

### Not found (404)

Returned when the ticket or comment does not exist, is archived, or is outside the caller's visibility scope.

### Unauthenticated (401)

```json
{ "success": false, "errors": { "detail": ["Authentication credentials were not provided."] } }
```
