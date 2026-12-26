# Review Fixes

## 2026-12-26 — MCP tool loop + ChatPage (Bugbot)

| Finding | Fix |
|--------|-----|
| Chat in-flight / wrong-thread confirm | `requestConversationId` guard + sidebar `navigationDisabled` while sending |
| RAG regen drops ticket tool JSON | `ticket_tools_ran`; grounded LLM only when no MCP ticket tools |
| No search-then-write | Multi-round loop; reads before writes in same model turn |
| `add_ticket_comment` 500 on missing id | Validation message in `write_prepare` |

## 2026-12-24

| Finding | Fix |
|--------|-----|
| `src/data/chroma` committable | `.gitignore` + delete directory |
| Chat `ValueError` leaks internals | Removed branch; wrap retrieval in `RetrievalError` |
| RAG/Chroma failures unlogged | `RetrievalError` + `_assistant_error_response` / handler logging |
| Docker `COPY . .` includes secrets/node_modules | `.dockerignore` |
| Login page hard-coded passwords | `import.meta.env.DEV` only |
| `ingest_knowledge_base` silent exit | `CommandError` |

## 2026-12-24 — Phase 3 + 4

| Finding | Fix |
|--------|-----|
| Re-summarize all history every turn | `summary_through_message_id` watermark |
| Summary LLM failure kills chat | `try_summarize_conversation`; only when grounded |
| MCP 5xx/HTML in tool errors | Generic HTTP messages in `_parse_error` |
| Smoke test leaks full env | `get_default_environment()` + JWT vars only |
| Untrusted ticket/memory in prompts | Extra system + MCP instructions |

## 2026-12-24 — Phase 5

| Finding | Fix |
|--------|-----|
| Stale `pending_action` while user sends unrelated chat | Gate in `resolve_controls`; re-prompt confirm/cancel |
| LangGraph dropped `_intent` between nodes | Store `ticket_id` / `write_tool` / `write_args` on `AgentState` |
| SLA questions routed as ticket read (`ticket` substring) | Narrow read phrases; require `#id` or explicit ticket phrases |