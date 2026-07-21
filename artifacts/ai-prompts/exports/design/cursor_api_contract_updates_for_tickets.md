# API contract updates for tickets
_Exported on 21/07/2026 at 15:04:59 GMT+5:30 from Cursor (3.12.29)_

---

**User**

Update the @artifacts/api-contract.md  according to requirement of application-
"A small application for managing support tickets. Internal users create, update, comment on, search, and progress tickets through a defined lifecycle."
So in our api-contract we need to add missing APIs as well, like update ticket (we can use drf viewset for CRUD API), and same for comments. We need API route for moving and assigning the tickets 

---

**Cursor**

I'll review the current API contract and related design docs so we can add the missing ticket and comment endpoints.


Updating the API contract to cover full CRUD, lifecycle transitions, assignment, comments, and search—aligned with the data model, permissions, and architecture.


Updated `artifacts/api-contract.md` to cover the full support-ticket API surface. Summary of what was added:

### New / expanded sections

1. **Conventions** — pagination shape, soft delete, error format, OpenAPI paths

2. **Auth** — added `POST /api/v1/auth/token/refresh/`

3. **Tickets (DRF ViewSet CRUD)**
   - `GET /api/v1/tickets/` — list with `status`, `priority`, `search`, and `page` filters
   - `POST /api/v1/tickets/` — create
   - `GET /api/v1/tickets/{id}/` — retrieve
   - `PATCH` / `PUT /api/v1/tickets/{id}/` — update `title`, `description`, `priority` only
   - `DELETE /api/v1/tickets/{id}/` — soft archive

4. **Lifecycle & assignment (custom actions)**
   - `POST /api/v1/tickets/{id}/transition/` — move status through the state machine
   - `POST /api/v1/tickets/{id}/assign/` — assign/reassign (admin only)

5. **Comments (nested ViewSet)**
   - Full CRUD at `/api/v1/tickets/{ticket_id}/comments/` and `.../comments/{id}/`

6. **CSV export** — `GET /api/v1/tickets/export/` (scoped to `created_by`)

7. **Permissions matrix** — maps requestor / agent / admin rules to `apps/users/permissions.py`

8. **Validation & error responses** — field rules and standard HTTP error shapes

### Design choices documented

- `status` and `assigned_to` are **read-only** on standard create/update; they go through dedicated `transition` and `assign` endpoints (matches ADR-010 and your RBAC helpers).
- `search` query param filters `title` and `description` (per ADR-016).
- Ticket list is role-scoped via `tickets_visible_to_user`.

This lines up with M3 in `implementation-plan.md` and the architecture in `docs/ARCHITECTURE.md`. If you want, I can move on to implementing these endpoints next.

---

**User**

Lets plan to develop the backend APIs based on @artifacts/api-contract.md and other docs. Follow the guidelines and rules. Make a new branch from main named backend_apis, this time we will generate a PR for main. 

---

**Cursor**

I'll explore the codebase and docs to see what's already in place for M3, then draft a backend API plan on branch `backend_apis`.


Checking for domain exceptions and comment permission gaps:


I have enough context: M2 is done, M3 API code is missing, and settings are ready. Creating the implementation plan.


---

**User**

Implement the plan as specified, it is attached for your reference. Do NOT edit the plan file itself.

To-do's from the plan have already been created. Do not create them again. Mark them as in_progress as you work, starting with the first one. Don't stop until you have completed all the to-dos.

---

**Cursor**

Starting M3 backend API implementation: creating the branch and verifying the baseline.


Baseline verified. Implementing auth endpoints and core services.


Implementing services, permissions, serializers, views, and URLs together so the app stays importable.


All tests pass. Updating documentation, then committing and opening the PR.


Creating grouped commits per the plan, then pushing and opening the PR.


M3 backend API implementation is complete on branch `backend_apis`. Summary:

## What was built

### Auth
- `POST /api/v1/auth/token/` — email + password JWT login
- `POST /api/v1/auth/token/refresh/` — refresh access token

### Tickets (`TicketViewSet`)
- Full CRUD with role-scoped list/retrieve
- Filters: `status`, `priority`; search on `title`/`description`
- `POST .../transition/` — state machine enforced in services
- `POST .../assign/` — admin-only assignment
- `GET .../export/` — CSV scoped to `created_by`

### Comments (nested ViewSet)
- CRUD at `/api/v1/tickets/{ticket_id}/comments/`

### Architecture layers added
| Layer | Files |
|-------|-------|
| Services | `exceptions.py`, `services.py` |
| Selectors | extended `selectors.py` |
| Permissions | `api_permissions.py`, comment helpers in `users/permissions.py` |
| I/O | `serializers.py`, `filters.py` |
| HTTP | `views.py`, `urls.py` |

## Validation
- **57 tests pass** (39 new)
- **Lint clean**

## Commits (7 grouped)
1. `a0d428d` — JWT auth
2. `93242d3` — services + state machine
3. `dd46bda` — comment permission helpers
4. `d712add` — serializers, filters, DRF permissions
5. `c4d8a2b` — views + URL routing
6. `d2c3b8e` — API integration tests
7. `fb4afa7` — docs + API contract

## PR status
Branch pushed to `origin/backend_apis`, but `gh pr create` failed because the logged-in `gh` account (`abhishek-baghel-sharebite`) cannot access `abhishek-baghel-ttn/ticket_management`.

Open the PR manually here:  
https://github.com/abhishek-baghel-ttn/ticket_management/pull/new/backend_apis

Or switch `gh` to the `abhishek-baghel-ttn` account and run:

```bash
gh pr create --base main --title "feat: M3 backend API — JWT auth, tickets, comments, state machine"
```

Next milestone is **M4 (Frontend)** — login page and ticket UI wired to these endpoints. Want me to start that?

---

**User**

Before generating PR for main, lets test the APIs first, spin up the docker container so that I can access APIs in browser or postman

---

**Cursor**

Checking the Docker setup and current environment before starting the containers.


Docker Compose is choking on an unquoted `$` in `.env`. I'll fix that, ensure users are seeded on startup, then bring the containers up.


Web container can't reach the database — investigating the Docker network and environment configuration.


DB container isn't on the Compose network. Recreating the stack cleanly.


Port 3306 is in use locally. Updating Docker Compose to avoid the conflict and restarting.


Containers are up. Verifying API endpoints:


Docker is running and the APIs are responding. Here’s how to test them.

## Containers running

| Service | URL / Port | Status |
|---------|------------|--------|
| **Web (Django/Gunicorn)** | http://localhost:8002 | Up |
| **Swagger UI** | http://localhost:8002/api/docs/ | 200 OK |
| **OpenAPI schema** | http://localhost:8002/api/schema/ | Available |
| **MySQL** | localhost:3307 (host) → 3306 (container) | Healthy |

Migrations ran and seed users were loaded on startup.

## Seeded credentials (Postman / browser)

| Email | Password | Role |
|-------|----------|------|
| `requestor@example.com` | `changeme123` | requestor |
| `agent@example.com` | `changeme123` | agent |
| `admin@example.com` | `changeme123` | admin |

## Quick Postman flow

**1. Get JWT token**
```
POST http://localhost:8002/api/v1/auth/token/
Content-Type: application/json

{
  "email": "requestor@example.com",
  "password": "changeme123"
}
```

**2. Use the token on protected endpoints**
```
Authorization: Bearer <access_token>
```

**3. Example endpoints**
- `GET  /api/v1/tickets/` — list tickets
- `POST /api/v1/tickets/` — create ticket
- `GET  /api/v1/tickets/1/` — ticket detail
- `POST /api/v1/tickets/1/transition/` — `{"status": "in_progress"}`
- `POST /api/v1/tickets/1/assign/` — `{"assigned_to": 2}` (admin only)
- `GET  /api/v1/tickets/1/comments/` — list comments
- `POST /api/v1/tickets/1/comments/` — `{"message": "..."}`
- `GET  /api/v1/tickets/export/` — CSV download

**Swagger UI** is the easiest browser option — open http://localhost:8002/api/docs/, click **Authorize**, and paste `Bearer <access_token>`.

## Verified locally
- JWT login returns access + refresh tokens
- Ticket create and list work with authentication

## Fixes applied to get Docker running
1. **Port 3306 conflict** — host MySQL was using 3306, so DB is now published on **3307**
2. **Auto-seed on startup** — `docker-compose.yml` runs `seed_users` after migrate
3. **`.env` secret key** — escaped `$` so Docker Compose doesn’t corrupt the value

## Useful commands
```bash
docker compose ps          # check status
docker compose logs web    # view app logs
docker compose down        # stop containers
```

Note: README lists port `8000`, but Docker serves on **8002** per `docker-compose.yml`.

Once you’re happy with manual testing, we can open the PR to `main`.

---

**User**

Yes open the PR to main

---

**Cursor**

Checking branch state and preparing the PR to `main`.


Committing Docker fixes from testing, then pushing and opening the PR.


The branch is pushed and ready. I opened the GitHub compare page in your browser to create the PR.

**Branch:** `backend_apis` → `main` (8 commits, including Docker fixes)  
**Remote:** `origin/backend_apis` at `7bc71e6`

`gh pr create` failed because your CLI is logged in as `abhishek-baghel-sharebite`, while the repo is under `abhishek-baghel-ttn`. Git push works via SSH, but `gh` uses its own token.

**Compare / create PR:**  
https://github.com/abhishek-baghel-ttn/ticket_management/compare/main...backend_apis?expand=1

If the browser tab didn’t open, use that link and click **Create pull request**.

### Suggested PR title
```
feat: M3 backend API — JWT auth, tickets, comments, state machine
```

### Suggested PR body
```markdown
## Summary

- Implements the full M3 backend API per `artifacts/api-contract.md`
- JWT auth (`/api/v1/auth/token/`, `/api/v1/auth/token/refresh/`) with email-based login
- Ticket CRUD ViewSet with status/priority filters, search, transition and assign actions, CSV export
- Nested comment CRUD under `/api/v1/tickets/{id}/comments/`
- Role-based DRF permissions wired to existing `apps.users.permissions` helpers
- State machine enforced in `apps.tickets.services` with integration tests
- Docker Compose updated for port 8002, MySQL on 3307, and auto-seed on startup

## Test plan

- [x] `make lint` passes
- [x] `make test` — 57 tests pass (39 new API/service tests)
- [x] Docker Compose smoke test — JWT login, ticket create/list via http://localhost:8002
- [x] JWT obtain, refresh, and invalid credentials
- [x] Ticket CRUD with requestor/agent/admin scoping
- [x] Valid and invalid status transitions
- [x] Admin-only ticket assignment
- [x] Nested comment CRUD with permission enforcement
- [x] CSV export scoped to `created_by`
```

To use `gh` for future PRs on this repo, switch accounts:
```bash
gh auth login
```

Paste the PR URL here once it’s created and I can help with review or merge prep.

---

**User**

https://github.com/abhishek-baghel-ttn/ticket_management/pull/1 

---

**Cursor**

Checking PR #1 status and details.


PR #1 is open: [feat: M3 backend API — JWT auth, tickets, comments, state machine](https://github.com/abhishek-baghel-ttn/ticket_management/pull/1)

`backend_apis` → `main` with **8 commits** and **+1,812 / −49** lines across 28 files.

### What's included

| Area | Deliverables |
|------|----------------|
| Auth | Email-based JWT login + refresh |
| Tickets | CRUD, filters, search, transition, assign, CSV export |
| Comments | Nested CRUD under tickets |
| Domain | State machine in `services.py`, DRF permissions |
| Tests | 57 passing (39 new API/service tests) |
| Docker | Port 8002, MySQL on 3307, auto-seed on startup |
| Docs | API contract, PROJECT_STATUS, test results |

### Pre-merge checklist

- [x] `make lint` / `make test` pass locally
- [x] Docker smoke test (login + ticket create/list on `:8002`)
- [ ] PR CI checks green (if configured)
- [ ] Squash or merge per your repo preference

### After merge

1. `git checkout main && git pull`
2. Next milestone: **M4 Frontend** (login page, ticket list/detail, Alpine.js + JWT)

I can't read PR comments or CI from here (`gh` is on a different GitHub account). If you want help with review comments, merge conflicts, or starting M4, say the word.

