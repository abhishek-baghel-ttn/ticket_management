# Design Prompt History

## Session 2026-07-13 — Architecture and ADR setup

### Prompt (summary)

Design the system architecture for the ticket management app. Document layered structure, auth flow, settings split, and initial ADRs.

### AI response (summary)

Created `docs/ARCHITECTURE.md` with request lifecycle diagrams, app responsibilities, and settings table. Started `docs/DECISIONS.md` with ADRs for split settings, layered architecture, src/ layout, JWT auth, MySQL/SQLite test split.

### Accepted

Layered flow: view → serializer → service → selector → model. JWT via SimpleJWT. Settings split (base/dev/prod/test).

### Changed

Added server-rendered frontend ADR (ADR-007) instead of SPA — simpler for assessment scope.

### Rejected (and why)

SPA with React — rejected; assessment allows any JS library but server-rendered + Alpine.js is simpler and matches Django strengths.

## Session 2026-07-14 — API contract and data model

### Prompt (summary)

Design the API contract and data model for tickets, comments, auth, filters, transitions, and CSV export. Follow snake_case JSON and consistent error format.

### AI response (summary)

Wrote `artifacts/api-contract.md` with all endpoints, request/response shapes, pagination, error envelope. Wrote `artifacts/data-model.md` with entity fields, relationships, and role definitions.

### Accepted

RESTful endpoints under `/api/v1/`. Nested comments under tickets. Dedicated `transition` action for status changes. Paginated lists with django-filter.

### Changed

Added soft-delete behaviour to contract (archived records excluded from lists).

### Rejected (and why)

GraphQL API — rejected; REST is sufficient and matches DRF tooling.

## Session 2026-07-15 — UI flow design

### Prompt (summary)

Design UI flows for login, ticket list, detail, create/edit, error states, and CSV export button.

### AI response (summary)

Wrote `artifacts/ui-flow.md` covering page navigation, filter/search on dashboard, status transition on detail, comment form, and error handling (401 redirect, validation toasts).

### Accepted

Login → dashboard → detail/create flow. Filter by status/priority. Export button on dashboard.

### Changed

Role-aware action visibility documented (assign button admin-only, etc.).

### Rejected (and why)

N/A

## Session 2026-07-21 — CSV export contract update

### Prompt (summary)

Update api-contract and ADR-013 after CSV export bug fix — export scope should match dashboard visibility, sentence-case column formatting.

### AI response (summary)

Updated `artifacts/api-contract.md` export section and ADR-013 in `docs/DECISIONS.md`. Documented sentence-case headers and enum values.

### Accepted

Export uses `tickets_visible_to_user` scoping. Sentence-case formatting documented.

### Changed

N/A

### Rejected (and why)

Extracting `_to_sentence_case` to a shared util — deferred as single-use helper in the export view.
