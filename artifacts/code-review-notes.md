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
5. `docs: C2 demo, architecture, ADR-023, project status`
6. `chore: review and implementation prompt artifacts`

### Commits created

| Hash | Message |
|------|---------|
| `d71aeb4` | feat(assistant): LangGraph agent, confirmations, in-process ticket tools |
| `6cd3b9d` | test(assistant): agent, confirmation, and scenario coverage |
| `b75a308` | feat(users): display name on login; seed Abhishek |
| `dda659c` | feat(frontend): chat UX and conversation persistence |
| `2216333` | docs: C2 demo guide and Phase 7 architecture |
| `b53ab7f` | chore: review and implementation artifacts |

### Prior review — 2026-12-24 (Phase 5 pre-test)

See git commits `ef968f7` … `b3b2a40` for Phase 3–4.