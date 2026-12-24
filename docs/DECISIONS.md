# Architectural Decisions

## ADR-001: Split Settings Module

**Decision**: Use `base.py`, `development.py`, `production.py`, `test.py` settings split.

**Why**: Keeps shared config DRY while allowing environment-specific overrides. Test settings use SQLite to avoid MySQL dependency in CI.

## ADR-002: Layered App Architecture

**Decision**: Each app uses `models → selectors → services → serializers → views`.

**Why**: Separates read/write concerns, keeps views thin, makes business logic testable in isolation. Aligns with Django community best practices for larger projects.

## ADR-003: src/ Layout

**Decision**: Place all application code under `src/` with `manage.py` at project root.

**Why**: Prevents accidental imports from project root. Standard pattern for modern Python packaging.

## ADR-004: JWT Authentication via SimpleJWT

**Decision**: Use `djangorestframework-simplejwt` for login and API authentication. All ticket and comment endpoints require a valid JWT.

**Why**: Stateless auth suits the DRF API + Alpine.js AJAX pattern. Login uses seeded user credentials — no registration flow. Access/refresh token rotation is already configured.

## ADR-005: MySQL for Production, SQLite for Tests

**Decision**: MySQL in development/production; SQLite in-memory for pytest.

**Why**: MySQL matches production requirements. SQLite in tests avoids external dependencies and runs faster.

## ADR-006: drf-spectacular for OpenAPI

**Decision**: Use `drf-spectacular` instead of deprecated `coreapi` schema generation.

**Why**: Actively maintained, generates OpenAPI 3.0 schema, provides Swagger UI and ReDoc out of the box.

## ADR-007: Server-Rendered Frontend

**Decision**: Django Templates + TailwindCSS + Alpine.js (no React/Vue).

**Why**: Keeps frontend simple and co-located with backend. Alpine.js provides interactivity without a build-heavy SPA framework. AJAX calls to DRF APIs with JWT Bearer tokens.

## ADR-008: Consistent API Error Format

**Decision**: Custom exception handler wraps all DRF errors in `{success: false, errors: {...}}`.

**Why**: Predictable error structure for frontend consumers and API clients.

## ADR-009: Incremental Milestone Development

**Decision**: Build incrementally — scaffolding, data layer, backend API, frontend, testing.

**Why**: Each milestone is reviewable and deployable. Reduces risk of over-engineering early.

## ADR-010: Ticket Status State Machine in Service Layer

**Decision**: Enforce ticket status transitions in `services.py`, not in models or views.

**Why**: Business rules belong in the service layer. Keeps models as pure schema and makes transition logic unit-testable.

## ADR-011: Seeded Users with Login (No Registration UI)

**Decision**: User accounts are created via seed command or fixture. Users log in with email + password to obtain a JWT. No self-service registration or user-management UI.

**Why**: Matches the project requirement for pre-defined internal users while still enforcing authenticated access for all ticket operations.

## ADR-012: Comment as Ticket Sub-resource

**Decision**: Comments live in `apps.tickets` as a related model. API exposed as `/api/v1/tickets/{id}/comments/`.

**Why**: Comments are tightly coupled to tickets. A separate app adds unnecessary complexity.

## ADR-013: CSV Export Scoped to Dashboard Visibility

**Decision**: Export endpoint returns the same tickets the user sees on the dashboard via `tickets_visible_to_user` (requestors: own tickets; agents/admins: all tickets).

**Why**: Export must match list visibility so users do not get header-only files when viewing tickets they did not create.

## ADR-014: Priority Field on Tickets

**Decision**: Add a `priority` field with choices (e.g. `low`, `medium`, `high`, `critical`).

**Why**: Required by the domain spec. Also serves as a filter dimension on the ticket list.

## ADR-015: snake_case Naming Convention

**Decision**: All Python code, model fields, API JSON keys, and database columns use snake_case.

**Why**: Django and Python convention. External specs may use camelCase conceptually; the codebase does not.

## ADR-016: Filter by Status and Priority

**Decision**: Ticket list endpoint supports filtering by `status` and `priority` via `django-filter`.

**Why**: Satisfies the search/filter requirement. Extensible to full-text search later.

## ADR-017: Artifacts Folder for Lifecycle Documentation

**Decision**: Workflow documentation (requirements, prompt history, reflection) lives in `artifacts/`. Lifecycle Cursor skills in `.cursor/skills/` map to `artifacts/ai-prompts/` for prompt logging.

**Why**: Matches submission structure. Application docs in `docs/` stay focused on the product. Skills guide workflow activities; rules hold coding conventions.

## ADR-018: SystemBaseModel with Soft Delete

**Decision**: All domain models inherit `SystemBaseModel` with `created_at`, `updated_at`, `created_by`, `updated_by`, and `archive_status`. Default manager excludes archived records; `all_objects` includes all.

**Why**: Consistent audit trail and soft-delete pattern across entities without duplicating fields per model.

## ADR-019: Three-role RBAC (requestor, agent, admin)

**Decision**: User `role` is one of `requestor`, `agent`, or `admin`. Permission helpers in `apps/users/permissions.py` define access rules. Requestors are scoped to own tickets; agents act on assigned tickets; admins have full operational access.

**Why**: Requestors and agents serve different purposes in a support workflow. Storing roles on the user model and centralizing checks prepares M3 API enforcement without Django Groups complexity.


## ADR-020: C2 Assistant on Django + Isolated Chat Frontend

**Decision**: Extend the existing Django/DRF ticket system with `apps.assistant` for AI capabilities. Use React + Vite only for the chatbot UI; ticket CRUD remains on Django templates + Alpine.

**Why**: Preserves JWT, RBAC, and layered architecture already built for M1–M5. Matches C2 capability requirements without rewriting the backend to FastAPI.

## ADR-021: Gemini Flash + Local MiniLM Embeddings + Chroma

**Decision**: Use Google Gemini Flash for chat/routing/summarization. Use local `sentence-transformers/all-MiniLM-L6-v2` for RAG embeddings. Persist vectors in on-disk Chroma under `data/chroma/`.

**Why**: PDF-aligned free-tier Gemini for LLM calls; local embeddings avoid re-ingest API cost while learning chunking. Chroma provides metadata + persistence for a small synthetic KB (citations, re-ingest workflow) with less glue than FAISS for this scope.

## ADR-022: MCP Tools Call DRF with Injected User JWT

**Decision**: Implement an MCP server (official Python SDK) whose ticket tools call existing `/api/v1/` endpoints via HTTP with a server-injected Bearer token — never a `user_id` argument from the LLM.

**Why**: Authorization stays in Django (`permissions.py`, selectors). Satisfies assessment scenario 8 and mirrors real-world “AI acts as the logged-in user” patterns.

## ADR-023: In-Process Ticket Tools for Chat Agent

**Decision**: The React chat agent invokes ticket operations via `apps.assistant.agent.ticket_internal` (selectors + services) using the authenticated `User` from the chat request. MCP and manual smoke tests continue to use `DrfTicketClient` over HTTP with `ASSISTANT_USER_JWT`.

**Why**: A single-worker Gunicorn process deadlocks when handling `POST /assistant/chat/` and synchronously calling the same app over HTTP on `:8002`. In-process calls preserve RBAC, remove latency, and keep MCP/HTTP parity for external tool hosts.
