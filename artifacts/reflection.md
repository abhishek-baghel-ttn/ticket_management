# Reflection

## What I Built

A support ticket management system for internal users: login, create/list/filter/search tickets, view and edit details, add comments, change status through a strict state machine, and export tickets as CSV. The backend is Django 5.2 + DRF with JWT auth, MySQL persistence, and a layered architecture. The frontend uses Django templates, TailwindCSS, and Alpine.js. I delivered all Core requirements plus several Stretch goals (auth, roles, Docker, OpenAPI, Cursor rules/skills).

## How I Used AI (across the lifecycle)

Cursor was my only AI tool. I used it for requirement breakdown, milestone planning, API/data model design, incremental code generation (one milestone per branch), test writing, debugging two production issues (static 404s, CSV export), code review before merge, and documentation updates. Persistent context came from `.cursor/rules/`, `.cursor/skills/`, and `docs/` + `artifacts/` files. I logged key sessions in `artifacts/ai-prompts/`.

## What AI Helped With Most

- Scaffolding the layered Django structure quickly while staying consistent with conventions
- Generating boilerplate (serializers, ViewSets, test fixtures) so I could focus on business rules
- State machine service and integration tests — AI produced a solid first draft I validated against the PDF rules
- Debugging the Docker static 404 — AI traced WhiteNoise/volume-mount interaction faster than manual trial-and-error
- Grouped commit plans during code review sessions

## What AI Got Wrong

- Initial CSV export scoped to `created_by` only — worked for requestors but returned empty files for agents/admins who see broader ticket sets on the dashboard. I caught this during manual testing, not tests.
- Occasionally suggested putting business logic in serializers or models — I rejected these per ADR-002 and ADR-010.
- Suggested a `/me` endpoint and Alpine.js E2E tests — valid ideas but out of scope; deferred.
- Early implementation-plan milestone table was not auto-updated as work progressed — I had to maintain `PROJECT_STATUS.md` manually.

## How I Validated AI Output

- Ran `make lint` and `make test` after every change (18 → 105 tests over the project)
- Read diffs before accepting, especially permissions and queryset scoping
- Manual smoke testing in Docker for UI flows
- Cross-checked API responses against `artifacts/api-contract.md`
- Code-review-and-commit skill before merging each milestone branch

## What I Would Improve Next

- Write export-scoping tests earlier (agent/admin visibility) to catch the CSV bug in CI
- Add browser E2E tests for Alpine.js flows
- Fill lifecycle artifacts as I go, not at the end — several were left as templates until submission week
- Add a `/me` endpoint to remove the frontend email→role workaround

## Reusable Workflow

Prompts, rules, specs, and templates worth reusing:

- `.cursor/rules/` — always-on Django/frontend/testing conventions
- `.cursor/skills/` — lifecycle workflow (planning, design, implementation, testing, debugging, code-review-and-commit)
- `artifacts/ai-prompts/` — session logging format (prompt, response, accepted, changed, rejected)
- Milestone branch strategy with PR-per-milestone
- ADR pattern in `docs/DECISIONS.md` to prevent re-litigating decisions
