---
name: documentation
description: Guides updating project and lifecycle documentation. Use when updating README, architecture docs, API docs, or submission artifacts.
---

# Documentation

## When to Use

- After completing a milestone or feature
- When architecture or API changes
- Preparing PR description or reflection

## Application Docs (`docs/`)

| File | Update when |
|------|-------------|
| `PROJECT.md` | Scope, stack, or structure changes |
| `ARCHITECTURE.md` | App responsibilities or flows change |
| `DECISIONS.md` | New architectural decision |
| `PROJECT_STATUS.md` | Milestone progress changes |

## Lifecycle Artifacts (`artifacts/`)

| File | Purpose |
|------|---------|
| `pr-description.md` | PR summary, features, testing, known limitations |
| `reflection.md` | What was built, lessons learned, improvements |
| `final-ai-usage-summary.md` | Summary of AI usage across lifecycle |

## Workflow

1. Identify which docs are affected by the change.
2. Update concisely — no filler or duplication across files.
3. Keep application docs separate from lifecycle artifacts.
4. Log this session in `artifacts/ai-prompts/documentation.md`.

## PR Description Template

```markdown
# PR Description

## Summary
## Features Implemented
## Technical Changes
## Database Changes
## Testing Done
## Known Limitations
## Future Improvements
```

## Output Checklist

- [ ] Relevant `docs/` files updated
- [ ] `artifacts/pr-description.md` updated (if preparing PR)
- [ ] `artifacts/ai-prompts/documentation.md` entry added
