---
name: implementation
description: Guides incremental code generation following project architecture. Use when implementing models, services, views, serializers, or frontend templates.
---

# Implementation

## When to Use

- Writing application code after planning and design are done
- Implementing a specific feature or milestone task

## Workflow

1. Confirm design artifacts exist (`artifacts/api-contract.md`, `artifacts/data-model.md`).
2. Read relevant rules: `01-python-django.mdc`, `02-frontend.mdc`.
3. Implement incrementally — one layer at a time:
   - Models → migrations → selectors → services → serializers → views → URLs
   - Templates → static JS → Alpine interactivity
4. Run `make lint` and `make test` after each logical unit.
5. Do not skip layers (no business logic in views).
6. Log this session in `artifacts/ai-prompts/implementation.md`.

## Before Finishing

- [ ] Code follows layered architecture
- [ ] snake_case naming throughout
- [ ] No secrets in code
- [ ] Migrations generated via `makemigrations`
- [ ] Lint passes

## Output Checklist

- [ ] Feature code implemented
- [ ] `artifacts/ai-prompts/implementation.md` entry added
- [ ] Suggest commit message (do not commit unless asked)
