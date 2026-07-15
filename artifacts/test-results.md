# Test Results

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
