---
name: code-review-and-commit
description: Guides code review of changes, then commits in small functional groups when review passes. Use when reviewing pull requests, examining diffs, validating AI-generated code, or preparing to commit milestone work.
---

# Code Review and Commit

## When to Use

- Before committing significant changes
- After AI generates code
- Reviewing a feature branch or PR
- End of a milestone or feature slice — review first, then commit in groups

## Review Checklist

- [ ] Logic correct; edge cases handled
- [ ] No business logic in views or serializers
- [ ] State machine rules enforced in services
- [ ] Auth enforced on protected endpoints
- [ ] snake_case naming consistent
- [ ] No secrets or debug code in diff
- [ ] Tests cover new behavior (especially state machine)
- [ ] No unnecessary dependencies added

## Workflow

### Phase 1 — Review

1. Run `git status`, `git diff`, and `git log -5 --oneline` to understand the full change set.
2. Read every changed file; challenge AI output against project rules and design artifacts.
3. Run `make lint` and `make test`.
4. Document findings in `artifacts/code-review-notes.md`:

```markdown
# Code Review Notes

## Review Summary — YYYY-MM-DD

### Observations
### Changes Made After Review
### Suggestions Rejected (and why)
### Commit Plan (if approved)
```

5. Apply fixes for any issues found; log fixes in `artifacts/review-fixes.md`.

### Phase 2 — Decide

| Outcome | Action |
|---------|--------|
| **Critical** issues remain | Do **not** commit. Fix first, then re-review. |
| **Suggestion** / **Nice to have** only | Note in review doc. Commit only if user accepts or issues are trivial. |
| **No negative issues** | Proceed to Phase 3 — grouped commits. |

**Negative issues** = Critical findings, failing lint/tests, or unresolved logic/security problems.

### Phase 3 — Grouped commits (only when review passes)

Commit changes in **small, logical groups** — one concern per commit, aligned with a single piece of functionality.

**Grouping rules:**

- One commit = one functional slice (e.g. models, permissions, seed data, tests, docs).
- Do not mix unrelated concerns (e.g. models + README in one commit).
- Keep each commit reviewable in isolation — aim for a focused diff, not a single large dump.
- Follow project commit format from `00-general.mdc`:

```
<type>: <summary>

Optional body explaining why when non-obvious.
```

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `config`.

**Commit procedure** (per group):

1. Run in parallel: `git status`, `git diff`, `git log -5 --oneline`.
2. Stage only files for **that** functional group.
3. Commit with a HEREDOC message.
4. Run `git status` to verify.
5. Repeat until the working tree is clean (or only intentionally untracked files remain).

**Example groups** (adapt to actual changes):

1. `feat: add SystemBaseModel and apps.core shared app`
2. `feat: add custom User model with requestor/agent/admin roles`
3. `feat: add role permission checks for ticket access control`
4. `feat: add ticket selectors for visibility and export scoping`
5. `feat: add user seed data module and seed_users command`
6. `test: add model, selector, and permission tests`
7. `docs: update architecture and M2 project status`

**Never commit:**

- `.env` or secrets
- Unrelated drive-by changes
- Broken or untested code

If a pre-commit hook fails, fix the issue and create a **new** commit — do not amend unless hooks auto-modified files and amend rules are satisfied.

### Phase 4 — Log

1. Log this session in `artifacts/ai-prompts/code-review.md`.
2. List commits created (hash + message) in the review notes.

## Feedback Format

- **Critical**: Must fix before merge or commit
- **Suggestion**: Consider improving
- **Nice to have**: Optional enhancement

## Output Checklist

- [ ] Review completed
- [ ] `make lint` and `make test` pass
- [ ] `artifacts/code-review-notes.md` updated
- [ ] `artifacts/review-fixes.md` updated (if fixes applied)
- [ ] Grouped commits created (if no negative issues)
- [ ] `artifacts/ai-prompts/code-review.md` entry added
