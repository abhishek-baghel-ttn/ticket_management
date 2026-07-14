# API Contract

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

## Tickets

### GET /api/v1/tickets/

Purpose: List tickets (paginated, filterable).

Query params: `status`, `priority`, `page`

### POST /api/v1/tickets/

Purpose: Create ticket.

Request:
```json
{
  "title": "...",
  "description": "...",
  "priority": "medium",
  "assigned_to": 1
}
```

### Validation Rules

- `title`: required, max 255 chars
- `priority`: one of `low`, `medium`, `high`, `critical`
- `status`: read-only on create; changed via transition endpoint

### Error Responses

```json
{ "success": false, "errors": { "field": ["message"] } }
```
