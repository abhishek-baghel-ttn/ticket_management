# Code Review Prompt History

## Session 2026-12-24 — Phase 3 + 4 review before commit

### Prompt (summary)
Review uncommitted MCP + memory work with Bugbot; fix blockers like prior review.

### AI response (summary)
Bugbot found 4 must-fix areas; applied watermark summarization, non-fatal summary, MCP error sanitization, minimal smoke env, prompt hardening. 133 tests pass.

### Accepted
Grouped commit plan in code-review-notes.

### Changed
Write-tool confirmations deferred to Phase 5.

### Rejected (and why)
—

## Session 2026-12-24 — Assistant uncommitted review and phased commits

### Prompt (summary)
Review uncommitted assistant work with Sonnet/Bugbot; fix blockers; commit by phase.

### AI response (summary)
Bugbot found 5 must-fix items (Chroma gitignore, error leakage, RAG wrapping, .dockerignore, login credentials). Fixed all, 122 tests passed, four commits after Phase 0 foundation.

### Accepted
Must-fix remediations and grouped commit plan.

### Changed
Deferred rate limits, LLM timeouts, and transaction narrowing to later phases.

### Rejected (and why)
N/A

## Session 2026-07-15 — M2 data layer review and commit

### Prompt (summary)
Run code-review-and-commit skill on M2 data layer changes.

### AI response (summary)
Reviewed full diff, ran lint/tests (18 passed), found no critical issues, committed in 9 grouped commits on `data_layer` branch.

### Accepted
Grouped commit plan per skill workflow.

### Changed
N/A

### Rejected (and why)
N/A

## Session 2026-07-17 — M4 frontend integration review and commit

### Prompt (summary)
Move M4 frontend changes to `Frontend_integration` branch and run code-review-and-commit skill.

### AI response (summary)
Reviewed full diff, ran lint/tests (57 passed), no critical issues. Committed in 5 grouped commits on `Frontend_integration`.

### Accepted
Grouped commit plan per skill workflow.

### Changed
N/A

### Rejected (and why)
N/A

## Session 2026-07-21 — M5 testing review and commit

### Prompt (summary)
Create testing branch and run code-review-and-commit for M5 test coverage.

### AI response (summary)
Reviewed M5 test diff, ran lint/tests (103 passed), no critical issues. Committed in 5 grouped commits on `testing` branch.

### Accepted
Grouped commit plan per skill workflow.

### Changed
N/A

### Rejected (and why)
N/A

## Session 2026-07-21 — CSV export bugs review and commit

### Prompt (summary)
Run code-review-and-commit on CSV export fixes, then push and open PR to main.

### AI response (summary)
Reviewed visibility and sentence-case CSV fixes, ran lint/tests (105 passed), updated stale export docs, committed in 3 grouped commits on `bugs` branch, pushed and opened PR.

### Accepted
Grouped commit plan; doc updates for ADR-013 and api-contract.

### Changed
Export scope and column formatting docs aligned with implementation.

### Rejected (and why)
Extract `_to_sentence_case` to util — deferred as single-use helper.

## Session 2026-12-24 — Phase 5 LangGraph review (pre-manual test)

### Prompt (summary)
Review Phase 5 agent code before manual testing, same process as Phase 3+4.

### AI response (summary)
Read full diff; updated `artifacts/code-review-notes.md` and `review-fixes.md`. Fixed pending-action gate when user sends another message mid-confirmation; added test. Lint + agent tests pass.

### Accepted
Block turns until confirm/cancel when `pending_action` is set.

### Changed
Documented suggestions (heuristic router, HTTP loopback, KB gate, reload UX).

### Rejected (and why)
In-process ticket services — deferred for MCP/DRF parity.

## Session 2026-12-24 — Phase 5–7 review and grouped commits

### Prompt (summary)
Code review in same style as Phase 3–4; commit if all fine.

### AI response (summary)
Reviewed full diff; lint + 35 assistant tests + 146/147 full suite (RAG integration env). Six grouped commits: agent, tests, users/auth name, frontend UX, docs, artifacts.

### Accepted
Grouped commit plan executed.

### Changed
Minor lint fix on assistant tests conftest.

### Rejected (and why)
N/A

## Session 2026-12-26 — MCP + Gemini 3.5 tool loop (Bugbot)

### Prompt (summary)
Code review with same approach (Bugbot + checklist) after thought_signature fix.

### AI response (summary)
Bugbot: 3 Critical, 1 Medium (validated). Lint pass; assistant 35 pass; full test 1 RAG integration fail. Logged in code-review-notes; no code fixes (review-only).

### Accepted
Findings table and commit-block until Critical items fixed or waived.

### Changed
—

### Rejected (and why)
—
