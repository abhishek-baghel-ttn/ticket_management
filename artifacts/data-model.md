# Data Model

## User

| Field | Type | Notes |
|-------|------|-------|
| id | BigAutoField | PK |
| name | CharField | |
| email | EmailField | unique, login identifier |
| role | CharField | choices: agent, manager |

Seeded via management command — no registration UI.

## Ticket

| Field | Type | Notes |
|-------|------|-------|
| id | BigAutoField | PK |
| title | CharField(255) | required |
| description | TextField | |
| priority | CharField | low, medium, high, critical |
| status | CharField | open, in_progress, resolved, closed, cancelled |
| assigned_to | FK → User | nullable |
| created_by | FK → User | |
| created_at | DateTimeField | auto |
| updated_at | DateTimeField | auto |

## Comment

| Field | Type | Notes |
|-------|------|-------|
| id | BigAutoField | PK |
| ticket | FK → Ticket | |
| message | TextField | required |
| created_by | FK → User | |
| created_at | DateTimeField | auto |

## Relationships

```
User 1──* Ticket (created_by)
User 1──* Ticket (assigned_to)
Ticket 1──* Comment
User 1──* Comment (created_by)
```
