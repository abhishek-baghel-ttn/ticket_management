# Acceptance Criteria

## Core

- [x] User can log in with seeded credentials (JWT)
- [x] User can create a ticket via the UI
- [x] User can view all tickets from the database
- [x] User can open a ticket detail view
- [x] User can update ticket fields and reassign
- [x] User can add comments
- [x] Status changes only through valid transitions; invalid ones rejected
- [x] Data remains available after restart
- [x] User can export own tickets as CSV

## Validation

- [x] Backend validation prevents invalid records
- [x] Meaningful error states shown in UI

## Error Handling

- [x] API returns consistent error format
- [x] Frontend displays validation errors clearly

## Testing

- [x] State-machine integration tests pass
- [x] API tests cover CRUD and auth

## Documentation

- [x] README setup instructions work
- [x] No secrets committed to repo
