# UI Flow

## Login

1. User opens `/login/`
2. Enters email + password
3. Frontend calls `POST /api/v1/auth/token/`
4. Token stored; redirect to ticket list

## Ticket List

1. Authenticated user sees paginated tickets
2. Filter by status and priority
3. Click ticket → detail view
4. "Create Ticket" button → create form
5. "Export CSV" button → download own tickets

## Ticket Detail

1. View ticket fields and comments
2. Edit title, description, priority, assignee
3. Change status (valid transitions only)
4. Add comment

## Error States

- Login failure → inline error message
- Validation errors → field-level messages
- Invalid status transition → toast/alert with reason
- 401 → redirect to login
