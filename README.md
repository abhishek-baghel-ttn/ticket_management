# Support Ticket Management System

An internal support ticket application built with Django, DRF, and JWT authentication. Users log in with seeded credentials to create tickets, add comments, manage status transitions, and export their tickets as CSV.

## Tech Stack

- Python 3.13 / Django 5.2 LTS
- Django REST Framework + SimpleJWT
- MySQL
- TailwindCSS + Alpine.js (frontend — M4)
- pytest, Ruff, Black, isort

## Quick Start (Local)

```bash
# 1. Create virtual environment
python3.13 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements-dev.txt

# macOS: install MySQL client libraries required by mysqlclient
# brew install mysql pkg-config

# 3. Configure environment
cp .env.example .env

# 4. Start MySQL (or use Docker for DB only)
# Ensure DB_NAME, DB_USER, DB_PASSWORD match your MySQL instance

# 5. Run migrations and seed users
python manage.py migrate
python manage.py seed_users   # available after M2

# 6. Build frontend CSS
npm install
npm run build:css   # or: make build-css

# 7. Start development server
python manage.py runserver
```

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

The Docker image builds Tailwind CSS during `docker build` and rebuilds it on container start (volume mounts overwrite static assets from the host).

- App: `http://localhost:8002/`
- Login: `http://localhost:8002/login/`
- API docs: `http://localhost:8002/api/docs/`

## Development Commands

```bash
make test      # Run pytest
make lint      # Run ruff
make format    # Run black, isort, ruff format
make migrate   # Run migrations
make seed      # Seed development users
make build-css # Build Tailwind CSS
make watch-css # Watch and rebuild CSS during development
make ingest-kb # Index RAG knowledge into Chroma
make assistant-install  # npm install for React chat UI
make assistant-dev      # Vite dev server on :5173
```

## Support Assistant (React chat UI)

1. Ensure API is running (`docker compose up` or `make run`) and `GOOGLE_API_KEY` is set.
2. Run `python manage.py ingest_knowledge_base --reset` once.
3. Copy `frontend/.env.example` → `frontend/.env` (defaults: API `http://localhost:8002/api/v1`).
4. `make assistant-install && make assistant-dev`
5. Open `http://localhost:5173/chat` — or use **Support Assistant** in the Django navbar.

Design notes: [`docs/ASSISTANT_UI_DESIGN.md`](docs/ASSISTANT_UI_DESIGN.md)

**Demo script & scenario matrix:** [`docs/ASSISTANT_DEMO.md`](docs/ASSISTANT_DEMO.md)

**Chat ticket actions** spawn the **stdio MCP server** per turn (`ASSISTANT_USER_JWT` from the
user's Bearer token) and Gemini **selects tools** from MCP declarations plus in-process
`search_knowledge` (RAG). `write_prepare` duplicate checks use HTTP DRF with the same JWT.
Set `ASSISTANT_USE_MCP_STDIO=false` only for local debugging (falls back to in-process/HTTP).

**Docker / Gunicorn:** MCP stdio calls the ticket API over HTTP on the same host. Use **at least 2 Gunicorn workers** (see `docker-compose.yml`) so one worker can serve loopback while another runs the chat request.

**Tests:** `make test-assistant` (pytest marker `assistant`).

### MCP ticket tools (Phase 3)

Stdio MCP server (`mcp_ticket_server`) exposes ticket tools that call the same DRF APIs as the web UI, using a **server-injected** JWT (`ASSISTANT_USER_JWT`) — tools never accept `user_id`.

```bash
# Obtain an access token (e.g. POST /api/v1/auth/token/), then:
export ASSISTANT_USER_JWT="<access>"
export TICKET_API_BASE_URL=http://localhost:8002/api/v1
make mcp-ticket-server
```

Tools: `get_ticket_details`, `search_tickets`, `create_ticket`, `add_ticket_comment`, `update_ticket_status`.

**Do not** run `python -m mcp_ticket_server` alone in an interactive terminal — it speaks JSON-RPC on stdin and will log parse errors if no MCP client is connected.

**Automated tests:** `pytest mcp_ticket_server/tests src/apps/assistant/tests/test_mcp_tools_integration.py`

**Manual smoke test** (API up, valid access token):

```bash
curl -s -X POST http://localhost:8002/api/v1/auth/token/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"requestor@example.com","password":"changeme123"}'
# Copy access (not refresh) into:
export ASSISTANT_USER_JWT="eyJ..."
make mcp-smoke-test
```

## Seeded Users

After running `make seed` (or `python manage.py seed_users`):

| Email | Name | Role | Password |
|-------|------|------|----------|
| requestor@example.com | Abhishek | requestor | changeme123 |
| agent@example.com | Marcus Johnson | agent | changeme123 |
| admin@example.com | Sarah Mitchell | admin | changeme123 |

Use these credentials for local development and JWT login once M3 is implemented.

## Project Structure

```
src/
  config/          # Django project settings and URLs
  apps/
    core/          # SystemBaseModel and shared infrastructure
    users/         # Seeded user model, JWT login, role permissions
    tickets/       # Tickets, comments, status machine, CSV export
docs/              # Application architecture and documentation
artifacts/         # Lifecycle docs, prompt history, submission artifacts
database/          # Database setup notes and seed data
.cursor/           # Rules (conventions) and skills (lifecycle workflows)
```

See [docs/PROJECT.md](docs/PROJECT.md) for full details.

## Implementation Milestones

| Milestone | Scope |
|-----------|-------|
| M1 | Scaffolding (done) |
| M2 | Models, migrations, seed users (done) |
| M3 | Backend API (JWT, CRUD, comments, CSV) |
| M4 | Frontend templates |
| M5 | Integration and API tests |
