# Data Model

## SystemBaseModel (abstract)

Inherited by `User`, `Ticket`, and `Comment`.

| Field | Type | Notes |
|-------|------|-------|
| created_at | DateTimeField | auto on create |
| updated_at | DateTimeField | auto on update |
| created_by | FK → User | nullable; set in services |
| updated_by | FK → User | nullable; set in services |
| archive_status | BooleanField | `True` = soft-deleted |

Default manager (`objects`) excludes `archive_status=True`. Use `all_objects` to include archived records.

## User

| Field | Type | Notes |
|-------|------|-------|
| id | BigAutoField | PK |
| name | CharField | |
| email | EmailField | unique, login identifier |
| role | CharField | choices: requestor, agent, admin |
| + SystemBaseModel fields | | |

Seeded via `fixtures/users.json` and `python manage.py seed_users` — no registration UI.

### Roles

| Role | Purpose |
|------|---------|
| requestor | Submits tickets; scoped to own tickets |
| agent | Works assigned tickets |
| admin | Full operational access |

## Ticket

| Field | Type | Notes |
|-------|------|-------|
| id | BigAutoField | PK |
| title | CharField(255) | required |
| description | TextField | |
| priority | CharField | low, medium, high, critical |
| status | CharField | open, in_progress, resolved, closed, cancelled |
| assigned_to | FK → User | nullable |
| + SystemBaseModel fields | | `created_by` = ticket author |

## Comment

| Field | Type | Notes |
|-------|------|-------|
| id | BigAutoField | PK |
| ticket | FK → Ticket | |
| message | TextField | required |
| + SystemBaseModel fields | | `created_by` = comment author |

## Relationships

```
User 1──* Ticket (created_by)
User 1──* Ticket (assigned_to)
Ticket 1──* Comment
User 1──* Comment (created_by)
```
