# Planning Prompt History

Group prompt history by planning activity. For each session capture: prompt summary, AI response summary, what you accepted, changed, rejected, and why.

## Session 2026-07-13 — Initial project setup and milestone planning

### Prompt (summary)

Read the assessment PDF and set up the ticket management project. Break requirements into milestones (M1–M5), create project docs, acceptance criteria, and implementation plan. Use Django 5.2, DRF, MySQL, TailwindCSS, Alpine.js.

### AI response (summary)

Created project scaffolding (M1): split settings, app shells, Docker, pytest/Ruff/Black tooling, Cursor rules and skills, `docs/PROJECT.md`, `artifacts/requirements-analysis.md`, `artifacts/acceptance-criteria.md`, `artifacts/implementation-plan.md`.

### Accepted

Five-milestone incremental plan (scaffolding → data → API → frontend → testing). Layered architecture pattern. Artifacts folder structure per assessment PDF.

### Changed

Mapped PDF camelCase field names to Django snake_case in docs. Added JWT auth and roles as Stretch (not in Core PDF) but implemented early for realism.

### Rejected (and why)

Generating the full application in one pass — rejected per assessment guidance to work incrementally by milestone.

## Session 2026-07-14 — M2 data layer planning

### Prompt (summary)

Plan M2 data layer: User, Ticket, Comment models with SystemBaseModel, role permissions, selectors, seed command, and tests.

### AI response (summary)

Proposed model fields, FK relationships, role choices, soft-delete via archive_status, permission helper functions, and ticket visibility selectors. Outlined migration and seed strategy.

### Accepted

SystemBaseModel with audit fields. Three roles (requestor, agent, admin). Selectors for read scoping separate from services for writes.

### Changed

Added `archive_status` soft delete as richer data model (Stretch evidence).

### Rejected (and why)

Putting visibility logic in model managers — kept in selectors per layered architecture ADR.

## Session 2026-07-21 — Assessment artifact gap review

### Prompt (summary)

Compare repo against assessment PDF. Identify pending artifacts, flows, and missing prompt history. Do not change repo.

### AI response (summary)

Audited all artifacts vs PDF requirements. Core app complete; lifecycle docs mostly empty templates. Listed 14 prioritized action items for submission.

### Accepted

Gap analysis as basis for filling remaining artifact templates.

### Changed

N/A

### Rejected (and why)

N/A — read-only audit session.
