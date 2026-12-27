# Code Review Notes

## Review Summary — 2026-12-24 (Phase 5–7 + UX polish)

**Scope:** LangGraph agent, in-process ticket tools, frontend chat UX, auth name, docs, tests (uncommitted since Phase 4 commits).

### Checklist

| Item | Status |
|------|--------|
| Layering | Pass — views thin; agent/tools/services separated |
| Auth | Pass — JWT; ticket ops as `request.user` in-process |
| Confirmations / lifecycle | Pass — pending_action; VALID_TRANSITIONS pre-check |
| Tests | `make test-assistant` 35 passed; full suite 139+ (RAG integration env-dependent) |
| Lint | Pass |
| Secrets | Pass |

### Observations

**Strengths**

- In-process `ticket_internal` avoids Gunicorn self-call deadlock (ADR-023).
- Create-ticket description parsing strips command boilerplate.
- URL `/chat/:id` restores threads on reload.
- Collapsible sources, welcome UX, user avatar initial.

**Suggestion (defer)**

- Follow-up questions like “which can be closed?” after a ticket list may still route to **RAG** (heuristic, no dialog memory). Improve with multi-turn tool context or LLM router later.
- `0004_alter_message_options` mirrors existing `Message.Meta.ordering` — harmless alignment migration.

### Changes made after review

| # | Fix |
|---|-----|
| 1 | `conftest.py` trailing newline (lint) |

### Commit plan

1. `feat(assistant): LangGraph agent, confirmations, in-process ticket tools`
2. `test(assistant): agent routing, confirmation, and scenario coverage`
3. `feat(users): return display name on token login; seed Abhishek`
4. `feat(frontend): chat persistence, welcome, sources, confirmations`
5. `docs: assistant demo, architecture, ADR-023, project status`
6. `chore: review and implementation prompt artifacts`

### Commits created

| Hash | Message |
|------|---------|
| `d71aeb4` | feat(assistant): LangGraph agent, confirmations, in-process ticket tools |
| `6cd3b9d` | test(assistant): agent, confirmation, and scenario coverage |
| `b75a308` | feat(users): display name on login; seed Abhishek |
| `dda659c` | feat(frontend): chat UX and conversation persistence |
| `2216333` | docs: assistant demo guide and Phase 7 architecture |
| `b53ab7f` | chore: review and implementation artifacts |

### Prior review — 2026-12-24 (Phase 5 pre-test)

See git commits `ef968f7` … `b3b2a40` for Phase 3–4.

---

## Review Summary — 2026-12-26 (MCP stdio + google-genai tool loop)

**Scope:** Uncommitted work on `feature/c2-ai-assistant`: MCP stdio agent (`tool_loop`, `mcp_stdio`, `llm_tool_calling`), Docker/worker fixes, Gemini 3.5 `thought_signature` mitigation, chat date separators, docs.

**Method:** Bugbot branch diff + project checklist + `make lint` + `make test` / `make test-assistant`.

### Checklist

| Item | Status |
|------|--------|
| Layering | Pass — chat view thin; tool loop / MCP / write_prepare separated |
| Auth | Pass — MCP uses user Bearer JWT; DRF enforces ticket access |
| Confirmations | Pass pattern — **but** write path can queue wrong `ticket_id` without prior read (see Critical) |
| Secrets | Pass — `.env.example` only |
| Lint | Pass (`make lint`) |
| Tests | `make test-assistant` 35 passed; **full `make test` 146 passed / 1 failed** — `test_rag_integration` cannot download `all-MiniLM-L6-v2` from Hugging Face (proxy `403 Forbidden` in agent env); not a regression in app code |

### Bugbot findings (validated)

| Severity | Location | Finding | Verdict |
|----------|----------|---------|---------|
| Critical | `ChatPage.tsx:~172` | Race: in-flight chat/confirm applies to whichever thread is active when the response returns; confirm uses latest `activeConversationId`. | **Agree** — capture `conversationId` at send time; ignore or stash response if thread changed. |
| Critical | `tool_loop.py:~349` | If `search_knowledge` ran with chunks, reply uses grounded RAG-only path and **drops** `summary_turn` (ticket JSON). | **Agree** — use summary when any MCP ticket tool ran, or merge tool JSON into grounded prompt. |
| Critical | `tool_loop.py:~264` | Single tool round + early write return prevents search-then-write; `update_ticket_status` MCP has no `title_search`. | **Agree** — trade-off for Gemini 3.5; needs multi-round loop **without** replaying functionCall parts, or title resolution on write schema. |
| Suggestion | `write_prepare.py:136` | `add_ticket_comment` missing `ticket_id` → uncaught `KeyError`/500. | **Agree** — mirror `update_ticket_status` guard. |

### Additional observations

**Strengths**

- `GoogleGenaiToolCallingClient` + text-only history is the right fix for `thought_signature` on `gemini-3.5-flash-lite`.
- `release_db_connections_before_mcp()` outside `asyncio.run` avoids `SynchronousOnlyOperation`.
- Gunicorn `--workers 2` addresses MCP HTTP loopback deadlock.
- Confirmation tests mock `_mcp_session_run`; assistant suite stays fast and stable.

**Suggestion**

- Track whether MCP ticket tools ran in `_LoopScratch` (not only RAG flags) before choosing grounded vs summary reply.
- Pass `sending` into `ConversationSidebar` to disable thread switch / new chat during requests (defense in depth with conversation-id guard).
- Do not commit `.compare_repos/` (reference clones).

**Nice to have**

- Document single-round tool limit and scenario 10 workaround in `docs/ASSISTANT_DEMO.md` until multi-round is restored safely.

### Changes made after review

| # | Fix |
|---|-----|
| 1 | `ChatPage.tsx` — `requestConversationId` + ref guard; sidebar disabled while `sending` |
| 2 | `tool_loop.py` — `ticket_tools_ran`, multi-round text-only loop, read-before-write in mixed turns |
| 3 | `write_prepare.py` — safe `add_ticket_comment` ticket id |
| 4 | `test_tool_loop.py` — regression tests; shared fixtures in `conftest.py` |

### Commit plan (blocked)

Previously blocked; **Critical items addressed**. Suggested groups:

1. `feat(assistant): MCP stdio tool agent and google-genai tool calling`
2. `fix(assistant): tool-loop reply path and write guards`
3. `fix(frontend): guard in-flight chat against conversation switch`
4. `feat(frontend): chat date separators`
5. `config: docker workers, Gemini 3.5 default, requirements-ai`
6. `docs: assistant demo troubleshooting`
7. `test: assistant MCP mocks and confirmation`