# Code Review Notes

## Review Summary — 2026-12-24

**Reviewer:** Bugbot subagent (Claude Sonnet) + follow-up fixes in-session.

### Observations

- Five **must-fix** items: stray `src/data/chroma`, `ValueError` leakage in chat view, unwrapped RAG failures, missing `.dockerignore`, hard-coded dev credentials in React login.
- Several **nice-to-have** items deferred (rate limits, LLM timeout, transaction scope across Gemini, conversation history in prompts, JWT refresh in SPA).

### Changes Made After Review

- Added `.dockerignore`, `src/data/` to `.gitignore`, removed stray Chroma sqlite.
- `RetrievalError`, wrapped Chroma/retrieve; KB index check before persisting messages.
- Removed `ValueError` handler from `AssistantChatView`; log unhandled API errors in `custom_exception_handler`.
- React login seeds credentials only when `import.meta.env.DEV`.
- `ingest_knowledge_base` raises `CommandError` on failure.
- Tests for KB-not-indexed and retrieval safe messages; reverted cosmetic migration/ticket formatting diffs.

### Suggestions Rejected (and why)

- **Rate limiting / LLM timeout:** valid for production; out of scope for current milestone (documented for Phase 7).
- **Narrow transaction around Gemini:** architectural improvement; follow-up issue.
- **Update `.cursor/rules/02-frontend.mdc`:** note in PR / Phase 7 docs (React is intentional for C2).

### Commit Plan (approved)

1. `feat(assistant): add RAG ingest, Chroma retrieval, and tests`
2. `feat(assistant): add grounded Gemini chat API with safe errors`
3. `feat: add React support assistant UI, CORS, and dashboard FAB`
4. `chore: harden Docker and document assistant dev workflow`

### Commits created

| Hash | Message |
|------|---------|
| `9865868` | feat(assistant): add RAG ingest, Chroma retrieval, and tests |
| `7f66aa4` | feat(assistant): add grounded Gemini chat API with safe errors |
| `e0547c5` | feat: add React support assistant UI and dashboard entry FAB |
| `ee075c3` | chore: harden Docker for assistant and document dev workflow |