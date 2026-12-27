# Support Ticket Management System

An internal support ticket application built with Django, DRF, and JWT authentication.
Users log in to create tickets, add comments, manage status transitions, and export CSV.

**Phase 2**: A **Support Assistant** (React chat on `:5173`) answers policy questions from a local
knowledge base (RAG) and performs ticket reads/writes via a **Gemini tool agent** and
**stdio MCP** ticket tools.

## Tech Stack

- Python 3.13 / Django 5.2 LTS
- Django REST Framework + SimpleJWT
- MySQL
- TailwindCSS + Alpine.js (ticket dashboard — `:8002`)
- React + Vite (Support Assistant chat — `:5173`)
- Chroma + sentence-transformers (RAG), Google Gemini (`requirements-ai.txt`)
- MCP Python SDK + `mcp_ticket_server` (ticket tools over DRF)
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
cp .env.example .env   # set DB vars and GOOGLE_API_KEY for the assistant
docker compose up --build -d
```

The Docker image installs `requirements-ai.txt`, runs Gunicorn with **two workers** (needed
for MCP HTTP loopback), builds Tailwind on start, and runs migrations + `seed_users`.

| URL | Purpose |
|-----|---------|
| http://localhost:8002/ | Ticket dashboard (Django + Alpine) |
| http://localhost:8002/login/ | Ticket app login |
| http://localhost:8002/api/docs/ | OpenAPI (DRF) |

**Support Assistant** (separate dev server — see below): http://localhost:5173/chat

## Development Commands

```bash
make test      # Run pytest
make lint      # Run ruff
make format    # Run black, isort, ruff format
make migrate   # Run migrations
make seed      # Seed development users
make build-css # Build Tailwind CSS
make watch-css # Watch and rebuild CSS during development
make ingest-kb          # Index data/support_assistant_rag_knowledge_base into Chroma
make assistant-install  # npm install for React chat UI
make assistant-dev      # Vite dev server on :5173
make test-assistant     # pytest -m assistant (fast slice)
```

## Support Assistant

### What it does

- **RAG** — grounded answers from `data/support_assistant_rag_knowledge_base/` (Chroma + MiniLM).
- **Ticket tools** — live reads/writes through `mcp_ticket_server` (same DRF APIs and JWT as the UI).
- **Gemini** — function calling (`google-genai`) picks `search_knowledge` or MCP tools each turn.
- **Safety** — writes queue `pending_action`; the UI must **Confirm** before MCP runs create/update/comment.
- **Memory** — conversation history + optional summarization on long threads.

Deeper docs: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) (assistant section),
[`docs/ASSISTANT_UI_DESIGN.md`](docs/ASSISTANT_UI_DESIGN.md),
[`docs/ASSISTANT_DEMO.md`](docs/ASSISTANT_DEMO.md) (scenario matrix and troubleshooting).

### Run the assistant

You need **two processes**: API in Docker, chat UI on the host.

```bash
# 1) Backend (once per machine, or after code changes)
cp .env.example .env
# Edit .env: GOOGLE_API_KEY, GEMINI_MODEL=gemini-3.5-flash-lite (default in .env.example)
docker compose up --build -d

# 2) Index the knowledge base (once, or after KB file changes)
docker compose exec web python manage.py ingest_knowledge_base --reset

# 3) React chat UI (keep this terminal open)
cp frontend/.env.example frontend/.env   # VITE_API_URL → http://localhost:8002/api/v1
make assistant-install    # first time only
make assistant-dev        # http://localhost:5173
```

Open **http://localhost:5173/chat**, sign in with a seeded user (see table below).
Use the ticket dashboard at **http://localhost:8002/** to verify creates and status changes.

You do **not** start `mcp_ticket_server` manually for chat — Django spawns it over stdio on
each chat/confirm request and passes the user’s Bearer token as `ASSISTANT_USER_JWT`.

### Chat turn flow

```mermaid
flowchart TD
  UI[React chat POST /api/v1/assistant/chat/ + Bearer JWT]
  UI --> API[Django AssistantChatView]
  API --> Turn[run_tool_agent_turn]
  Turn --> MCP[Spawn mcp_ticket_server stdio]
  MCP --> List[list_tools + Gemini tool schemas]
  List --> Loop{Gemini tool round}
  Loop -->|search_knowledge| RAG[Chroma retrieve in Django]
  Loop -->|read tools| Read[MCP call_tool → DRF GET]
  Loop -->|write tools| Prep[prepare_write_action → pending_action]
  Prep --> UIConfirm[UI Confirm / Cancel]
  UIConfirm -->|Confirm| Write[MCP call_tool → DRF POST/PATCH]
  Loop -->|no tools left| Reply[Summarize or grounded RAG reply]
  RAG --> Reply
  Read --> Loop
  Write --> Done[Persist messages + response JSON]
  Reply --> Done
```

### Configuration

| Variable | Purpose |
|----------|---------|
| `GOOGLE_API_KEY` | Gemini chat and tool calling |
| `GEMINI_MODEL` | Default `gemini-3.5-flash-lite` in `.env.example` |
| `CHROMA_PATH` | On-disk vector store (default under `data/chroma/`) |
| `TICKET_API_BASE_URL` | Set in `docker-compose.yml` for MCP loopback (`127.0.0.1:8002`) |

### MCP tools package

`mcp_ticket_server` exposes: `get_ticket_details`, `search_tickets`, `create_ticket`,
`add_ticket_comment`, `update_ticket_status`. Tools call `/api/v1/` with a server-injected
JWT; the model never supplies `user_id`.

**Optional — manual MCP smoke** (not required for the chat UI):

```bash
# API running; obtain access token via POST /api/v1/auth/token/
export ASSISTANT_USER_JWT="<access>"
export TICKET_API_BASE_URL=http://localhost:8002/api/v1
make mcp-smoke-test
```

Do not run `python -m mcp_ticket_server` in an interactive shell without an MCP client on
stdin (JSON-RPC).

## Project Structure

```
src/
  config/              # Django settings and URLs
  apps/
    core/              # SystemBaseModel
    users/             # User model, JWT, roles
    tickets/           # Tickets, comments, state machine, CSV
    assistant/         # Chat API, RAG, tool agent, conversations
mcp_ticket_server/     # Stdio MCP — ticket tools via DRF + JWT
frontend/              # React Support Assistant (Vite)
data/
  support_assistant_rag_knowledge_base/   # Synthetic KB markdown
docs/                  # Architecture, demo guide, ADRs
artifacts/             # Lifecycle and prompt history
```

See [docs/PROJECT.md](docs/PROJECT.md) and [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md).

## Implementation Milestones

| Milestone | Scope |
|-----------|-------|
| M1 | Scaffolding |
| M2 | Models, migrations, seed users |
| M3 | Backend API (JWT, CRUD, comments, CSV) |
| M4 | Ticket frontend (Django templates + Alpine) |
| M5 | Integration and API tests |
| Assistant | RAG, MCP tools, Gemini agent, React chat, confirmations |
