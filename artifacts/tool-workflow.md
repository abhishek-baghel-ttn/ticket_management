# Tool Workflow

## Primary AI Tool Used

Cursor IDE — used as the sole AI-assisted development tool for the full lifecycle (planning through code review). Project rules (`.cursor/rules/`) and lifecycle skills (`.cursor/skills/`) provide persistent context across sessions.

## How I Provide Project Context

Before each significant task I point Cursor at:

- `docs/PROJECT.md` — scope, entities, milestones, conventions
- `docs/ARCHITECTURE.md` — layered architecture, auth flow, state machine
- `docs/DECISIONS.md` — ADRs so AI does not re-debate settled choices
- `docs/PROJECT_STATUS.md` — current milestone and what is already done
- `artifacts/api-contract.md` and `artifacts/data-model.md` — design contracts for implementation
- `.cursor/rules/` — always-on conventions (snake_case, thin views, no business logic in serializers)

For implementation I work one milestone at a time (M1–M5) on feature branches, never asking for the full app in one pass.

## Requirement Analysis

I started by reading the assessment PDF and writing `artifacts/requirements-analysis.md` and `artifacts/acceptance-criteria.md`. I asked Cursor to help break down Core vs Stretch, map PDF field names to Django snake_case, and list edge cases (invalid status transitions, role scoping, CSV export scope). I validated the breakdown myself against the PDF acceptance criteria before any coding.

## Planning and Design

Planning used the `planning` skill and `artifacts/implementation-plan.md` with five milestones (scaffolding → data → API → frontend → testing). Design sessions produced `artifacts/data-model.md`, `artifacts/api-contract.md`, `artifacts/ui-flow.md`, and `artifacts/design-notes.md`. I rejected AI suggestions that conflicted with ADRs (e.g. putting state-machine logic in the model or serializer).

## Code Generation

Code was generated incrementally per milestone on dedicated branches (`backend_apis`, `Frontend_integration`, `testing`, `bugs`). Each session had a narrow scope — e.g. "implement M3 APIs per api-contract.md" rather than "build the backend". I enforced the layered pattern: models → selectors → services → serializers → views.

## Validation of AI-Generated Code

After every AI-generated change I ran:

- `make lint` — Ruff, formatting
- `make test` — full pytest suite (grew from 18 → 105 tests)
- Manual smoke test via Docker (`docker compose up`) for UI flows
- Cross-check against `artifacts/api-contract.md` and acceptance criteria

I read diffs critically — especially permission checks, state-machine transitions, and queryset scoping — before accepting.

## Testing

I used the `testing` skill for M5. Cursor generated serializer unit tests, service/selector tests, API integration tests, and frontend URL smoke tests. I verified that state-machine integration tests explicitly cover valid transitions (succeed) and invalid transitions (400 rejection) as required by the assessment.

## Debugging

When issues arose (static asset 404s in Docker, CSV export returning headers only), I described symptoms, shared relevant files (settings, Dockerfile, export view), and asked Cursor to investigate root cause. I validated fixes by reproducing the bug, applying the fix, and re-running tests. Sessions logged in `artifacts/debugging-notes.md` and `artifacts/ai-prompts/debugging.md`.

## Code Review

Before merging each milestone I ran the `code-review-and-commit` skill: full diff review, lint/test gate, grouped commits by concern, documentation updates. Review notes in `artifacts/code-review-notes.md`. I rejected nice-to-have suggestions that expanded scope (e.g. `/me` endpoint, Alpine.js E2E) when smoke tests were sufficient.

## Information I Avoid Sharing

- Real passwords, API keys, or production credentials (only `.env.example` in repo)
- Internal company data unrelated to the exercise
- Full chat logs containing sensitive context — prompt history uses summaries only

## Reuse in Real Projects

This workflow is reusable: persistent rules + skills + artifact docs give Cursor enough context to stay consistent across sessions. Milestone branches, code-review-before-commit, and ADRs prevent AI from drifting. I would reuse `.cursor/rules/`, lifecycle skills, and the `artifacts/ai-prompts/` logging pattern on any Django or full-stack project.
