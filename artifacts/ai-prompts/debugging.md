# Debugging Prompt History

## Session 2026-07-17 — Static JS/CSS 404 in Docker

### Prompt (summary)

Docker app loads but CSS and JS return 404. Login page is unstyled. Investigate Django settings, static files config, and Dockerfile.

### AI response (summary)

Identified that Gunicorn does not serve static files like `runserver`. Docker volume mount overwrites built CSS from the image. Proposed WhiteNoise middleware, `collectstatic`, and CSS rebuild on container start.

### Accepted

WhiteNoise for static serving. Multi-stage Dockerfile CSS build. Container-start CSS rebuild for volume mounts.

### Changed

N/A

### Rejected (and why)

Serving static via nginx sidecar — over-engineered for local dev assessment scope.

## Session 2026-07-21 — CSV export returns headers only

### Prompt (summary)

CSV export downloads file with column headers but no data rows when logged in as agent/admin, even though dashboard shows tickets. Investigate export endpoint and selector.

### AI response (summary)

Found `tickets_for_export` filtered by `created_by=request.user` while dashboard uses `tickets_visible_to_user`. Proposed aligning export queryset with dashboard scoping. Also addressed sentence-case formatting for headers and status/priority values.

### Accepted

Reuse `tickets_visible_to_user` for export. Sentence-case CSV formatting.

### Changed

N/A

### Rejected (and why)

Keeping `created_by` filter and documenting as "own tickets only" — rejected because it contradicts dashboard visibility and user expectation.
