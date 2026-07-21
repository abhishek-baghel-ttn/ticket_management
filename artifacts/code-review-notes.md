# Code Review Notes

## Review Summary — 2026-07-17

### Scope
M4 frontend integration: Tailwind CSS pipeline, Django templates, Alpine.js client modules, TemplateViews/URLs, WhiteNoise static serving, Docker CSS build, and documentation updates.

### Observations
- Layered architecture respected: TemplateViews are thin; business logic stays in DRF services/API.
- `TicketDetailView` loads agent list for assign dropdown UI only — acceptable template context, not domain logic.
- JWT auth flow matches `artifacts/api-contract.md` (email login, Bearer token on API calls).
- WhiteNoise + `STATIC_URL = "/static/"` correctly fixes Gunicorn/Docker static 404s.
- Multi-stage Dockerfile builds CSS; compose rebuilds on start for volume mounts.
- `make lint` clean; 57 tests pass (no new frontend tests — noted as optional follow-up).
- No secrets in diff.

### Changes Made After Review
- Updated `docs/PROJECT_STATUS.md` next task: Docker CSS build marked complete.

### Suggestions Rejected (and why)
- **Nice to have**: Frontend URL smoke tests — deferred; not blocking M4 merge.
- **Nice to have**: `/me` API for role detection — out of scope; seed email map documented as UI-only workaround.

### Commit Plan (approved)
1. `feat: add Tailwind CSS build pipeline`
2. `feat: add Alpine.js client modules and template pages`
3. `fix: serve static assets with WhiteNoise for gunicorn and Docker`
4. `config: build frontend CSS in Docker image and on container start`
5. `docs: update M4 frontend status and setup instructions`

### Commits Created
| Hash | Message |
|------|---------|
| 553845a | feat: add Tailwind CSS build pipeline |
| 9879313 | feat: add Alpine.js client modules and template pages |
| 49566bd | fix: serve static assets with WhiteNoise for gunicorn and Docker |
| db6c912 | config: build frontend CSS in Docker image and on container start |
| f7c3ae9 | docs: update README with frontend build and Docker URLs |

## Review Summary — 2026-07-21

### Scope
M5 testing completion: serializer unit tests, extended service/selector/API/permission tests, exception handler tests, frontend URL smoke tests, and documentation updates.

### Observations
- 46 new tests added (103 total); all pass with `make lint` clean.
- Serializer tests validate constraints without duplicating API integration coverage.
- Service tests cover remaining CRUD/archive/assign flows and terminal state machine edges.
- Frontend smoke tests verify template routes render without testing Alpine.js E2E.
- No business logic changes; test-only diff.
- No secrets in diff.

### Changes Made After Review
None required.

### Suggestions Rejected (and why)
- **Nice to have**: Alpine.js browser E2E tests — deferred; smoke tests sufficient for M5.

### Commit Plan (approved)
1. `test: add ticket and comment serializer unit tests`
2. `test: extend service and selector unit tests`
3. `test: extend API integration and permission tests`
4. `test: add exception handler and frontend view smoke tests`
5. `docs: update M5 testing status and test artifacts`

### Commits Created
| Hash | Message |
|------|---------|
| ad1c16b | test: add ticket and comment serializer unit tests |
| 5cd4a9d | test: extend service and selector unit tests |
| 7b55bf2 | test: extend API integration and permission tests |
| 6b32fd7 | test: add exception handler and frontend view smoke tests |
| fb95618 | docs: update M5 testing status and test artifacts |
