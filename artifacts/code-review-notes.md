# Code Review Notes

## Review Summary — 2026-07-15

### Scope
M2 data layer on branch `data_layer`: SystemBaseModel, User/Ticket/Comment models, RBAC permissions, ticket selectors, seed data, tests, docs, and code-review-and-commit skill rename.

### Observations
- Layered architecture respected: models schema-only; reads in selectors; boolean checks in permissions.
- `SystemBaseModel` provides audit fields and soft-delete via `archive_status`.
- Custom `User` uses email login with `UserManager` and three roles (requestor, agent, admin).
- Seed data in `seed_data.py` with realistic names; fixture aligned.
- 18 tests pass; `make lint` clean.
- No secrets in diff.

### Changes Made After Review
None required.

### Suggestions Rejected (and why)
- **Nice to have**: Remove empty `src/apps/users/tests/conftest.py` — harmless; skipped.

### Commits Created
| Hash | Message |
|------|---------|
| bbb3b52 | feat: add SystemBaseModel and apps.core shared app |
| 0ab42ab | feat: add custom User model with requestor/agent/admin roles |
| 2ac2d8b | feat: add Ticket and Comment models |
| 8ef3ddd | feat: add role permission checks for ticket access control |
| aadc73d | feat: add ticket selectors for visibility and export scoping |
| 6aaa735 | feat: add user seed data and seed_users command |
| 4aaf958 | test: add model, selector, permission, and seed tests |
| 8b5c6c6 | docs: update architecture and M2 project status |
| d40a803 | config: rename code-review skill to code-review-and-commit |
