# Implementation Prompt History

## Session 2026-07-15 — M3 Backend API

### Prompt (summary)
Implement M3 backend APIs per api-contract.md on `backend_apis` branch; JWT auth, ticket/comment CRUD, transitions, assign, CSV export, tests, and PR to main.

### AI response (summary)
Implemented full layered API: auth endpoints, services with state machine, DRF serializers/filters/permissions, TicketViewSet and nested CommentViewSet, 39 new tests (57 total), updated PROJECT_STATUS and test-results.

### Accepted
- Plan phases 0–7 as specified

### Changed
- N/A

### Rejected (and why)
- N/A

## Session 2026-07-17 — M4 Frontend

### Prompt (summary)
Build M4 frontend layer: Django templates, Tailwind CSS, Alpine.js — login, dashboard, ticket detail, create/edit forms, reusable components, JWT auth flow consuming existing DRF APIs.

### AI response (summary)
Added Tailwind build pipeline, static JS modules (api/auth/utils/app), reusable template components, four page templates with role-aware UI, thin TemplateViews and URL routes. No API or business logic changes.

### Accepted
- Full M4 frontend scope per user spec

### Changed
- Omitted Category column (not in backend model)
- Login uses email field (matches JWT API)
- Role detection via seed email map for UI gating (no /me endpoint)

### Rejected (and why)
- Backend ordering_fields addition — kept API unchanged per instructions

## Session 2026-12-22 — Assistant phase 0 foundation

### Prompt (summary)
Execute Phase 0: branch, RAG knowledge pack, `apps.assistant` shell, env settings, ADRs; include Gemini API key steps.

### AI response (summary)
Created `feature/c2-ai-assistant`, copied synthetic KB to `data/support_assistant_rag_knowledge_base/`, added assistant models/API/tests, settings env vars, `requirements-ai.txt`, ADR-020–022.

### Accepted
Django assistant app with JWT-protected status/conversation endpoints; Chroma path gitignored.

### Changed
—

### Rejected (and why)
—

## Session 2026-12-22 — Assistant phase 1 RAG pipeline

### Prompt (summary)
Proceed with Phase 1: ingest, Chroma, sentence-transformers retrieval, tests.

### AI response (summary)
Added `apps/assistant/rag/*`, `ingest_knowledge_base` command, `make ingest-kb` / `make install-ai`, RAG settings, unit + mocked retrieve tests, optional slow integration test.

### Accepted
Heading-aware Markdown chunking, cosine similarity threshold for abstention.

### Changed
—

### Rejected (and why)
—

## Session 2026-12-23 — Assistant phase 2 grounded chat API

### Prompt (summary)
Start Phase 2: Gemini + RAG chat endpoint with persistence and abstention.

### AI response (summary)
Added prompts, Gemini LLM client, `chat_turn` service, `POST /api/v1/assistant/chat/`, error mapping, pytest with mocked retrieve/LLM.

### Accepted
Abstain without LLM when retrieval empty; injection-safe system prompt.

### Changed
—

### Rejected (and why)
—

## Session 2026-12-24 — Assistant phase 3 MCP ticket tools

### Prompt (summary)
Start Phase 3: stdio MCP server with five ticket tools calling DRF via injected JWT.

### AI response (summary)
Added `mcp_ticket_server` (FastMCP stdio, `DrfTicketClient`, five tools), Makefile/README, Docker `PYTHONPATH`, mocked + live_server integration tests (own ticket vs IDOR 404).

### Accepted
ADR-022: `ASSISTANT_USER_JWT` env only; no `user_id` tool args; DRF errors propagate as structured tool errors.

### Changed
—

### Rejected (and why)
—

## Session 2026-12-24 — Assistant phase 4 conversation memory

### Prompt (summary)
Move to next phase after MCP: multi-turn memory and summarization.

### AI response (summary)
Added `memory.py`, extended prompts and `chat_turn`, env settings for recent/summary thresholds, three tests in `test_memory.py`.

### Accepted
Inject summary + recent turns into grounded human prompt; Gemini summarizes when thread exceeds threshold.

### Changed
Removed whole-turn `transaction.atomic` on `chat_turn` (LLM outside transaction).

### Rejected (and why)
—

## Session 2026-12-24 — Assistant phase 5 LangGraph agent

### Prompt (summary)
Start next phase: wire ticket tools into chat via LangGraph router, confirmations, SPA UX.

### AI response (summary)
Added `apps/assistant/agent/` (intent, LangGraph, `DrfTicketClient` bridge, write prepare), `Conversation.pending_action`, chat API `confirm_pending` / `cancel_pending`, React `ConfirmationBar`, tests.

### Accepted
Bearer JWT from chat request drives in-process ticket tools; writes require confirmation.

### Changed
Chat with Authorization header uses agent path; force-authenticate-only tests keep RAG-only behavior.

### Rejected (and why)
—

## Session 2026-12-24 — Assistant phase 7 hardening

### Prompt (summary)
Move to next phase after manual testing and in-process ticket tool fix.

### AI response (summary)
Added `docs/ASSISTANT_DEMO.md`, scenario routing improvements, `pending_action` on conversation detail, pytest `assistant` marker, ADR-023, updated PROJECT_STATUS and ARCHITECTURE.

### Accepted
Documented demo matrix; `make test-assistant`; reopen thread restores confirmation prompt.

### Changed
Count/list open tickets and close-by-title intents.

### Rejected (and why)
—

## Session 2026-12-25 — MCP stdio + Gemini tool loop

### Prompt (summary)
Integrate MCP server and let the assistant identify/invoke tools (stdio pattern).

### AI response (summary)
Replaced heuristic LangGraph path with `tool_loop`: spawn `python -m mcp_ticket_server` per turn via `mcp_stdio.McpToolSession`, `list_tools` schemas + `search_knowledge`, Gemini `bind_tools` loop, writes still via `prepare_write_action` + confirm executes `call_tool` on MCP.

### Accepted
MCP stdio default `ASSISTANT_USE_MCP_STDIO=true`; DB connection released before MCP HTTP callback; tests mock `_mcp_session_run`.

### Changed
`runner` → `run_tool_agent_turn`; README and assistant demo doc updated. Legacy `graph.py`/`intent.py` remain for unit tests only.

### Rejected (and why)
—
