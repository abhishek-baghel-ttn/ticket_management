# Test Strategy

## Test Scope

- Ticket CRUD API
- Comment CRUD
- JWT authentication
- Status state machine (mandatory integration tests)
- CSV export
- Serializer validation
- Permission enforcement

## Unit Tests

- Service layer business rules
- State transition validation

## API / Integration Tests

- End-to-end API flows with authenticated client
- Valid and invalid status transitions
- Unauthenticated access rejected

## Edge Case Tests

- Invalid status transitions (e.g. open → closed)
- Missing required fields
- Export with no tickets

## Tests Not Covered (and why)

- Django admin UI (dev-only)
- Third-party library internals
- Alpine.js browser E2E flows (deferred — smoke tests cover template routes only)
