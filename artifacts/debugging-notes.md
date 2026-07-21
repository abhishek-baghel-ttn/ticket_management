# Debugging Notes

## Issue 1 — Static JS/CSS 404 in Docker

### Problem

After `docker compose up --build`, the app loaded but static assets (CSS, JS) returned 404. Login page rendered unstyled; Alpine.js modules failed to load.

### How I Investigated

1. Opened browser dev tools — confirmed 404 on `/static/css/output.css` and `/static/js/app.js`.
2. Checked `STATIC_URL`, `STATIC_ROOT`, and WhiteNoise middleware in settings.
3. Compared local `runserver` (works) vs Gunicorn in Docker (broken).
4. Inspected Dockerfile — CSS built in image but volume mount from host overwrote `src/static/`.
5. Verified `collectstatic` and WhiteNoise configuration.

### How AI Helped

Cursor traced the issue to Gunicorn not serving static files the way `runserver` does, and to the Docker volume mount overwriting built assets. Suggested WhiteNoise middleware and a container-start CSS rebuild step.

### What I Validated

- Confirmed 404s reproduced only in Docker, not local dev
- After adding WhiteNoise and rebuilding CSS on container start, assets served correctly
- `make test` still passed (no regression)

### Final Fix

- Added WhiteNoise middleware for static file serving in production/Docker
- Multi-stage Dockerfile builds Tailwind CSS during image build
- `docker-compose.yml` entrypoint rebuilds CSS on start when host volume is mounted
- Commits: `49566bd` (WhiteNoise), `db6c912` (Docker CSS build)

## Issue 2 — CSV Export Returns Headers Only (No Data)

### Problem

When logged in as agent or admin, clicking "Export CSV" downloaded a file with column headers but no ticket rows, even though the dashboard showed tickets.

### How I Investigated

1. Reproduced as `agent@example.com` — dashboard had tickets, CSV was empty.
2. Traced export endpoint to `tickets_for_export` selector.
3. Found selector filtered by `created_by=request.user` — agents/admins see tickets created by others on the dashboard but export only their own.
4. Compared with `tickets_visible_to_user` used by the list endpoint.

### How AI Helped

Cursor identified the scoping mismatch between list and export selectors. Proposed reusing `tickets_visible_to_user` for export so CSV matches what the user sees on the dashboard.

### What I Validated

- Export as requestor still returns only own tickets
- Export as agent/admin now includes all visible tickets
- Added sentence-case formatting for headers and status/priority values per revised requirement
- `make test` — 105 passed after fix

### Final Fix

- Changed export queryset to use `tickets_visible_to_user` instead of `created_by` filter
- Added `_to_sentence_case` helper for CSV column headers and enum values
- Commits: `58e6a98` (visibility), `febbcdf` (sentence case), `be550cc` (docs)
