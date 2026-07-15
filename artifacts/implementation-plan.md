# Implementation Plan

## Overview

Incremental milestone delivery for the support ticket management system.

## Task Breakdown

### M2 — Data Layer (Done)

- [x] `apps.core` with `SystemBaseModel`
- [x] Custom `User` model (requestor, agent, admin)
- [x] `Ticket` and `Comment` models
- [x] Role permission helpers
- [x] Migrations
- [x] `fixtures/users.json` and `seed_users` command
- [x] Model and permission tests

### M3 — Backend API

- [ ] JWT auth endpoints
- [ ] Ticket CRUD + filters
- [ ] Comment CRUD
- [ ] Status state machine
- [ ] CSV export
- [ ] DRF permission classes using role helpers

## Milestones

| Milestone | Scope | Status |
|-----------|-------|--------|
| M1 | Scaffolding | Done |
| M2 | Data layer | Done |
| M3 | Backend API | |
| M4 | Frontend | |
| M5 | Testing | |

## AI Usage Plan

Use lifecycle skills per activity; log sessions in `artifacts/ai-prompts/`.

## Risks

- Role enforcement gaps between helpers and API layer
- Custom user migration on dirty local databases

## Mitigation

- Permission helper unit tests in M2
- Document clean DB reset for local dev
