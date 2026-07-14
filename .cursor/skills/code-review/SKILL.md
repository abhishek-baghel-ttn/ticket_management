---
name: code-review
description: Guides code review of changes before merge or commit. Use when reviewing pull requests, examining diffs, or validating AI-generated code.
---

# Code Review

## When to Use

- Before committing significant changes
- After AI generates code
- Reviewing a feature branch or PR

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

1. Run `git diff` and read every changed file.
2. Run `make lint` and `make test`.
3. Challenge AI output — verify against project rules and design artifacts.
4. Document findings in `artifacts/code-review-notes.md`:

```markdown
# Code Review Notes

## Review Summary — YYYY-MM-DD

### Observations
### Changes Made After Review
### Suggestions Rejected (and why)
```

5. Apply fixes; log changes in `artifacts/review-fixes.md`.
6. Log this session in `artifacts/ai-prompts/code-review.md`.

## Feedback Format

- **Critical**: Must fix before merge
- **Suggestion**: Consider improving
- **Nice to have**: Optional enhancement

## Output Checklist

- [ ] Review completed
- [ ] `artifacts/code-review-notes.md` updated
- [ ] `artifacts/review-fixes.md` updated (if fixes applied)
- [ ] `artifacts/ai-prompts/code-review.md` entry added
