# Code Review Notes

## Review Summary — 2026-12-24 (Phase 3 + 4 uncommitted)

**Reviewer:** Bugbot (Sonnet) + in-session fixes.

### Observations (from Bugbot)

- **Memory:** Re-summarized full history every turn after threshold; summarization could 502 the chat; ran on abstention path.
- **MCP:** Raw HTML/5xx bodies forwarded to tools; full `os.environ` in smoke test; missing stderr logging on unexpected failures.
- **Security (deferred to Phase 5):** MCP write tools + untrusted ticket text — mitigated with instructions; confirmations still required when wiring LangGraph.

### Changes Made After Review

| # | Fix |
|---|-----|
| 1 | `summary_through_message_id` watermark + only fold new messages; transcript cap |
| 2 | `try_summarize_conversation` — non-fatal; summarization only on grounded (chunk) path |
| 3 | MCP `_parse_error` sanitizes non-JSON and 5xx |
| 4 | Prompt/server instructions: untrusted memory + tool output |
| 5 | Smoke test uses `get_default_environment()` + explicit JWT only |
| 6 | MCP logs unexpected tool failures to stderr |
| 7 | Message ordering tie-break `id`; clamp recent message limit ≥ 1 |
| 8 | Test for HTML 500 body; stricter summary assertion |

### Suggestions deferred (Phase 5 / 7)

- Rate limits, MCP JWT refresh for long-lived stdio, `select_for_update` on summary, write-tool confirmations, more MCP integration tests (transition/comment).

### Validation

- `make lint` — pass
- `make test` — 133 passed, 1 skipped

### Commit plan (when user approves)

1. `feat(mcp): add stdio ticket tools backed by DRF with injected JWT`
2. `feat(assistant): add conversation memory with incremental summarization`
3. `chore: mcp smoke test, Makefile, docs, migration`

### Commits created

| Hash | Message |
|------|---------|
| `ef968f7` | feat(mcp): add stdio ticket tools backed by DRF with injected JWT |
| `4dd14c1` | feat(assistant): add conversation memory with incremental summarization |
| `3761c70` | chore: add MCP smoke test, docs, and Phase 3–4 review artifacts |