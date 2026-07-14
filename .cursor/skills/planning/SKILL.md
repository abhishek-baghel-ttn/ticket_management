---
name: planning
description: Guides requirement analysis and implementation planning. Use when starting a feature, breaking down requirements, writing acceptance criteria, or creating an implementation plan.
---

# Planning

## When to Use

- New feature or milestone starting
- Requirements need clarification
- Before any significant implementation

## Workflow

1. Read `docs/PROJECT.md` and `docs/PROJECT_STATUS.md` for current scope.
2. Write or update `artifacts/requirements-analysis.md`:
   - Selected project option
   - Understanding in your own words
   - Functional and non-functional requirements
   - Assumptions and edge cases
3. Write or update `artifacts/acceptance-criteria.md` with checkboxes per feature.
4. Write or update `artifacts/implementation-plan.md`:
   - Task breakdown and milestones
   - Risks and mitigation
5. Explain approach, assumptions, and trade-offs before coding.
6. Log this session in `artifacts/ai-prompts/planning.md`.

## Prompt Log Entry

Append to `artifacts/ai-prompts/planning.md`:

```markdown
## Session YYYY-MM-DD — [feature/milestone]

### Prompt (summary)
### AI response (summary)
### Accepted
### Changed
### Rejected (and why)
```

## Output Checklist

- [ ] `artifacts/requirements-analysis.md` updated
- [ ] `artifacts/acceptance-criteria.md` updated
- [ ] `artifacts/implementation-plan.md` updated
- [ ] `artifacts/ai-prompts/planning.md` entry added
