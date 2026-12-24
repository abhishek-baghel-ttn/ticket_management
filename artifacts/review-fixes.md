# Review Fixes — 2026-12-24

| Finding | Fix |
|--------|-----|
| `src/data/chroma` committable | `.gitignore` + delete directory |
| Chat `ValueError` leaks internals | Removed branch; wrap retrieval in `RetrievalError` |
| RAG/Chroma failures unlogged | `RetrievalError` + `_assistant_error_response` / handler logging |
| Docker `COPY . .` includes secrets/node_modules | `.dockerignore` |
| Login page hard-coded passwords | `import.meta.env.DEV` only |
| `ingest_knowledge_base` silent exit | `CommandError` |