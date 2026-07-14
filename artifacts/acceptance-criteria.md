# Acceptance Criteria

## Core

- [ ] User can log in with seeded credentials (JWT)
- [ ] User can create a ticket via the UI
- [ ] User can view all tickets from the database
- [ ] User can open a ticket detail view
- [ ] User can update ticket fields and reassign
- [ ] User can add comments
- [ ] Status changes only through valid transitions; invalid ones rejected
- [ ] Data remains available after restart
- [ ] User can export own tickets as CSV

## Validation

- [ ] Backend validation prevents invalid records
- [ ] Meaningful error states shown in UI

## Error Handling

- [ ] API returns consistent error format
- [ ] Frontend displays validation errors clearly

## Testing

- [ ] State-machine integration tests pass
- [ ] API tests cover CRUD and auth

## Documentation

- [ ] README setup instructions work
- [ ] No secrets committed to repo
