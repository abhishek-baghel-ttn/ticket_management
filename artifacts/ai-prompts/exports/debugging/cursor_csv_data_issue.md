# CSV data issue
_Exported on 21/07/2026 at 15:05:20 GMT+5:30 from Cursor (3.12.29)_

---

**User**

create a new branch from main, name it bugs, and fix the csv issue. The csv file dont contains any data, only header rows exists. 

---

**Cursor**

I'll create a `bugs` branch from `main` and track down why the CSV export only has headers.


The export only filters by `created_by`, but agents and admins see all tickets on the dashboard — so their CSV ends up header-only. I'll align export with `tickets_visible_to_user`.


Created the `bugs` branch from `main` and fixed the CSV export issue.

## Root cause

CSV export used `tickets_for_export()`, which only included tickets where `created_by` matched the logged-in user. Agents and admins see **all** tickets on the dashboard via `tickets_visible_to_user()`, but they usually don't create those tickets — so export returned only the header row.

## Fix

Updated `tickets_for_export()` to reuse the same visibility logic as the dashboard:

```22:24:src/apps/tickets/selectors.py
def tickets_for_export(user: User) -> QuerySet[Ticket]:
    """Return tickets the user may include in a CSV export."""
    return tickets_visible_to_user(user)
```

**Behavior after fix:**
- **Requestor** — exports their own tickets (unchanged)
- **Agent / Admin** — exports all tickets visible on the dashboard

## Tests

- Updated selector test to assert export matches visible tickets
- Added API test for agent CSV export with requestor-created tickets
- All **104 tests pass**, lint clean

## Files changed

- `src/apps/tickets/selectors.py`
- `src/apps/tickets/tests/test_selectors.py`
- `src/apps/tickets/tests/test_api_export.py`

To verify with Docker: log in as `agent@example.com` or `admin@example.com`, create a ticket as the requestor, then click **Export CSV** — the file should include ticket rows, not just headers.

Suggested commit message:

```
fix: align CSV export with dashboard ticket visibility

Agents and admins saw tickets on the dashboard but got header-only
exports because export was scoped to created_by only.
```

Want me to commit this on the `bugs` branch?

---

**User**

Some issues that we need to fix in the csv file - 
1. The header row should be camel case without any underscores
2. Same as 1 should be done for columns - status and priority rows


---

**Cursor**

I'll update the CSV export so headers and status/priority values use camelCase without underscores.


I'll add a small camelCase formatter for CSV headers and for status/priority values.


Updated the CSV export formatting on the `bugs` branch.

## Changes

**Headers** — underscore fields are now camelCase:
- `assigned_to` → `assignedTo`
- `created_at` → `createdAt`
- `updated_at` → `updatedAt`

**Status & priority values** — snake_case values are converted to camelCase:
- `in_progress` → `inProgress`
- `low`, `medium`, `high`, `critical`, `open`, etc. stay unchanged (no underscores)

Example output:

```csv
title,description,priority,status,assignedTo,createdAt,updatedAt
Camel case ticket,Export formatting,high,inProgress,,2026-07-21T06:00:00+00:00,2026-07-21T06:00:00+00:00
```

## Files modified

- `src/apps/tickets/views.py` — added `_to_camel_case()` helper and applied it to headers and values
- `src/apps/tickets/tests/test_api_export.py` — added/updated tests for the new format

All **105 tests pass** and lint is clean.

Rebuild or restart Docker to pick up the change, then export again to verify. Want me to commit these fixes on `bugs`?

---

**User**

by mistake I wrote camelcase, it should be in sentence case (capitalization)

---

**Cursor**

Switching CSV headers and status/priority values from camelCase to sentence case.


Updated the CSV export to use **sentence case** instead of camelCase.

**Headers:**
`Title,Description,Priority,Status,Assigned to,Created at,Updated at`

**Status & priority values:**
- `in_progress` → `In progress`
- `high` → `High`
- `open` → `Open`
- etc.

Example row:

```csv
Title,Description,Priority,Status,Assigned to,Created at,Updated at
Sentence case ticket,Export formatting,High,In progress,,2026-07-21T06:00:00+00:00,2026-07-21T06:00:00+00:00
```

All 105 tests pass. Rebuild/restart Docker to pick up the change, then export again to verify.

---

**User**

do /code-review-and-commit , push and open the PR for main

---

**Cursor**

Running the code-review-and-commit workflow: gathering the change set, then reviewing, committing, pushing, and opening the PR.


Reviewing changed files and checking whether docs need updates for the export behavior change.


Review passed with no critical issues. Updating stale docs, then creating grouped commits.


## Code review — passed

Reviewed all changes on `bugs`. No critical issues.

| Check | Result |
|---|---|
| Logic & edge cases | Export scope matches dashboard visibility; sentence-case formatting correct |
| Layered architecture | Scoping in selectors; formatting in export view (presentation only) |
| Tests | 105 passed — visibility, sentence case, agent export covered |
| Lint | Clean |
| Secrets / deps | None |

**Suggestion (deferred):** Extract `_to_sentence_case` to a util — not needed for a single-use helper.

**Docs updated:** `api-contract.md`, ADR-013, `ARCHITECTURE.md` aligned with new behavior.

---

## Commits (3)

| Hash | Message |
|---|---|
| `58e6a98` | `fix: align CSV export with dashboard ticket visibility` |
| `febbcdf` | `fix: format CSV export headers and values in sentence case` |
| `be550cc` | `docs: update CSV export contract and architecture notes` |

---

## PR

**https://github.com/abhishek-baghel-ttn/ticket_management/pull/4**

Branch `bugs` is pushed and targets `main`.

