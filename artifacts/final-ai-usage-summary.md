# Final AI Usage Summary

## Overview

Cursor IDE was used as the sole AI development tool across the full lifecycle of a Django full-stack ticket management system (13–21 July 2026). Work was delivered in five milestones on feature branches, with prompt sessions logged in `artifacts/ai-prompts/`. AI generated most code drafts; I validated every change with lint, tests, manual smoke testing, and code review before merge.

## By Lifecycle Phase

| Phase | Tool | Key prompts | Outcome |
|-------|------|-------------|---------|
| Planning | Cursor | Break down assessment PDF into milestones; map entities to Django models; write acceptance criteria | M1–M5 plan, requirements-analysis.md, acceptance-criteria.md |
| Design | Cursor | Design API contract, data model, UI flows per layered architecture | api-contract.md, data-model.md, ui-flow.md, 19 ADRs |
| Implementation | Cursor | Implement M2 data layer; M3 backend APIs; M4 frontend templates + Alpine.js | 4 feature branches, 57 tests by M3 end, full UI by M4 |
| Testing | Cursor | Complete M5 — serializer, service, selector, API, smoke tests | 103 tests passing, test-results.md updated |
| Debugging | Cursor | Investigate static 404 in Docker; CSV export empty for agents/admins | WhiteNoise + CSS rebuild fix; export scoping aligned with dashboard |
| Code Review | Cursor | Run code-review-and-commit skill per milestone | Grouped commits, code-review-notes.md, 4 review sessions logged |
| Documentation | Cursor | Update PROJECT_STATUS, ARCHITECTURE, api-contract, test artifacts after each milestone | docs/ and artifacts/ kept current through M5 and bugs fix |

## Key Corrections Made to AI Output

1. **State machine location** — kept in `services.py`, not model or serializer (ADR-010)
2. **CSV export scoping** — changed from `created_by` filter to `tickets_visible_to_user` so export matches dashboard
3. **Static files in Docker** — added WhiteNoise and container-start CSS rebuild; AI identified root cause but I validated with browser dev tools
4. **Frontend role detection** — rejected `/me` endpoint suggestion; used seed email map as UI-only workaround
5. **Scope control** — rejected full-app generation requests; enforced one-milestone-per-session approach

## Reusable Artifacts

- `.cursor/rules/` (6 rule files) — persistent coding conventions
- `.cursor/skills/` (8 lifecycle skills) — structured workflow per activity
- `artifacts/ai-prompts/` — 10+ logged sessions with accept/reject rationale
- `docs/DECISIONS.md` — 19 ADRs preventing repeated design debates
- `artifacts/tool-workflow.md` — documented workflow for future projects
