# Requirement Analysis

## Selected Project Option

Support Ticket Management System

## My Understanding (in your own words)

Internal users need a ticket helpdesk: create tickets, list and filter them, view details, update fields, reassign, add comments, and progress tickets through a fixed status workflow. Users are pre-seeded — no registration UI. The signature requirement is the status state machine: only specific transitions are allowed and invalid ones must be rejected by the backend and surfaced clearly in the UI. Data must persist across restarts. Users can export their own tickets as CSV.

I chose to implement JWT authentication and role-based access (requestor, agent, admin) as Stretch, since it strengthens the real-world feel without adding user-management CRUD.

## Functional Requirements

**Core (mandatory)**

1. Create a ticket (title, description, priority, status defaults to Open)
2. List tickets with visibility scoped by role
3. View ticket detail including comments
4. Update ticket fields (title, description, priority, assignee)
5. Change status only through allowed transitions
6. Add comments to a ticket
7. Filter tickets (status, priority) and search (title, description)
8. Export own tickets as CSV with details
9. Backend validation on all writes
10. Meaningful error states in the UI

**Stretch (implemented)**

- JWT login/logout with protected API and UI routes
- Role-based permissions (requestor, agent, admin)
- OpenAPI documentation (Swagger UI)
- Docker setup for local development
- Reusable Cursor rules and lifecycle skills

## Non-Functional Requirements

- Layered Django architecture (models → selectors → services → serializers → views)
- snake_case naming throughout Python and API JSON
- Consistent API error envelope: `{ "success": false, "errors": { ... } }`
- Paginated list responses (page size 20)
- No secrets committed to the repository
- README with working local and Docker setup instructions
- Test suite with mandatory state-machine integration tests

## Assumptions

- "Self-generated tickets" for CSV export means tickets where `created_by` = the authenticated user (later extended so agents/admins see the same scope as the dashboard list).
- Seeded users are sufficient; no user CRUD UI is required.
- Email is the login identifier (not username).
- Soft delete via `archive_status` is acceptable as a richer data model; archived tickets are excluded from lists.
- Server-rendered templates + Alpine.js satisfy the "any JS library" frontend requirement.

## Clarifications (questions for a product owner)

1. Should agents see all tickets or only assigned/unassigned ones? **Assumed:** role-scoped visibility per `tickets_visible_to_user` selector.
2. Can a requestor reassign tickets? **Assumed:** no — only admin can assign; agents can update tickets they can see.
3. CSV export scope for agents — own tickets only or all visible? **Assumed:** match dashboard visibility (fixed in bugs branch).
4. Should comments be editable after posting? **Assumed:** no edit UI; archive/delete restricted by role.

## Edge Cases

- Invalid status transition (e.g. Open → Closed) → 400 with clear message
- Terminal states (Closed, Cancelled) → no further transitions
- Unauthenticated API access → 401
- Requestor accessing another user's ticket → 404 (not 403, to avoid leaking existence)
- Empty CSV export → header row only, still valid download
- Blank comment or missing title → serializer validation error
- Assigning to a non-agent user → service layer rejection
- Archived tickets excluded from list, detail, and export
