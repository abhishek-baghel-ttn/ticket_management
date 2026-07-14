---
name: update-project-status
description: Updates docs/PROJECT_STATUS.md after completing a milestone or significant task. Use when finishing a feature, milestone, or implementation phase.
---

# Update Project Status

## When to Use

- After completing a milestone task (M1–M5)
- After merging a significant feature
- When next tasks have changed

## Workflow

1. Read current `docs/PROJECT_STATUS.md`.
2. Mark completed items with `[x]` under the relevant milestone.
3. Update **Current Architecture** if new components were added.
4. Update **Conventions** if any convention changed.
5. Rewrite **Next Tasks** to reflect immediate priorities (max 5 items).
6. Do not duplicate content from `docs/ARCHITECTURE.md` or `docs/PROJECT.md`.

## Status File Structure

```markdown
# Project Status

## Project Summary
## Current Architecture
## Conventions
## Current Progress
### M1 — ...
### M2 — ...
## Next Tasks
```

## Also Check

- If architecture changed → update `docs/DECISIONS.md`
- If scope changed → update `docs/PROJECT.md`
- If milestone complete → update `artifacts/implementation-plan.md`

## Output Checklist

- [ ] `docs/PROJECT_STATUS.md` updated
- [ ] Related docs updated if needed
- [ ] Next tasks are actionable and ordered
