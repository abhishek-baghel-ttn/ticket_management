---
name: design
description: Guides architecture and API design before implementation. Use when designing models, API contracts, UI flows, or updating design notes.
---

# Design

## When to Use

- Before implementing models, endpoints, or UI
- When architecture decisions are needed
- When defining API contracts or data models

## Workflow

1. Review `docs/ARCHITECTURE.md` and `docs/DECISIONS.md`.
2. Update design artifacts:
   - `artifacts/design-notes.md` — architecture overview, frontend/backend/database design, validation and error handling strategy
   - `artifacts/data-model.md` — entities, fields (snake_case), relationships, indexes
   - `artifacts/api-contract.md` — endpoints, request/response shapes, validation rules, error responses
   - `artifacts/ui-flow.md` — page flows, user actions, error states
3. Add new decisions to `docs/DECISIONS.md` (ADR format) if architecture changes.
4. Log this session in `artifacts/ai-prompts/design.md`.

## Design Principles

- Models = schema only; business logic in services.
- JWT auth on all protected endpoints.
- State machine enforced in service layer.
- snake_case in Python and API JSON.

## Output Checklist

- [ ] `artifacts/design-notes.md` updated
- [ ] `artifacts/data-model.md` updated
- [ ] `artifacts/api-contract.md` updated
- [ ] `artifacts/ui-flow.md` updated (if UI involved)
- [ ] `docs/DECISIONS.md` updated (if new ADR needed)
- [ ] `artifacts/ai-prompts/design.md` entry added
