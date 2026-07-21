# Test Results

## M5 — Testing (2026-07-21)

```bash
make test
# 103 passed
make lint
# passed
```

Coverage added:

- Serializer unit tests (ticket write/transition/assign, comment, read)
- Service layer: ticket_update, ticket_archive, comment CRUD, terminal transitions, unassign, invalid assignee
- Selector tests: get_ticket_for_user, comments_for_ticket, archived exclusion
- API validation: missing title, blank comment, priority filter, archived exclusion, admin/agent update
- Permission tests: view scoping, archive restrictions
- Exception handler consistent error envelope
- Frontend URL smoke tests (login, dashboard, create, detail, edit)

## M3 — Backend API (2026-07-15)

```bash
make test
# 57 passed
make lint
# passed
```

Coverage:

- JWT auth (token obtain, refresh, invalid credentials)
- Ticket CRUD API with role scoping, filters, and search
- Status transitions (valid and invalid)
- Ticket assignment (admin only)
- Nested comment CRUD with permission enforcement
- CSV export scoped to `created_by`
- Service layer state machine and assignment rules
- Comment permission helpers

## M2 — Data Layer (2026-07-15)

```bash
make test
# 18 passed
make lint
# passed
```

Coverage:

- `SystemBaseModel` active/all_objects managers
- User model and role helpers
- Ticket and Comment models
- Role permission helpers (requestor, agent, admin)
- Ticket selectors (visibility and export scoping)
- `seed_users` management command
