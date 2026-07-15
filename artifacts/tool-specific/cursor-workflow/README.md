# Cursor Workflow

## Tool

Cursor IDE with project rules (`.cursor/rules/`) and lifecycle skills (`.cursor/skills/`).

## Context Provided to Cursor

- `docs/PROJECT.md` — scope and conventions
- `docs/ARCHITECTURE.md` — system design
- `docs/DECISIONS.md` — ADRs
- `docs/PROJECT_STATUS.md` — current progress
- `artifacts/` — lifecycle docs and prompt history

## Rules Applied

| Rule | Scope |
|------|-------|
| `00-general.mdc` | Always |
| `01-python-django.mdc` | `**/*.py` |
| `02-frontend.mdc` | `**/*.{html,css,js}` |
| `03-testing.mdc` | `**/tests/**/*.py` |
| `04-documentation.mdc` | `docs/**` |
| `05-ai-workflow.mdc` | Always |

## Lifecycle Skills Used

| Skill | Purpose |
|-------|---------|
| `planning` | Requirements and implementation plan |
| `design` | Architecture, API contract, data model |
| `implementation` | Code generation |
| `testing` | Test writing and results |
| `debugging` | Issue investigation |
| `code-review-and-commit` | Review changes; commit in small functional groups when clean |
| `documentation` | Doc and artifact updates |
| `update-project-status` | Milestone progress tracking |

## Prompt Export

Export selected Cursor chat sessions and append summaries to `artifacts/ai-prompts/<activity>.md`.
