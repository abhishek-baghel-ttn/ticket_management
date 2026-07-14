---
name: debugging
description: Guides systematic debugging and issue documentation. Use when investigating bugs, test failures, or unexpected behavior.
---

# Debugging

## When to Use

- Test failure or runtime error
- Unexpected API response or UI behavior
- Performance or data integrity issue

## Workflow

1. Reproduce the issue reliably.
2. Investigate systematically:
   - Read the error traceback
   - Check recent changes (`git diff`)
   - Add targeted logging or breakpoints
   - Isolate with minimal test case
3. Validate AI-suggested fixes — do not apply blindly.
4. Fix root cause, not symptoms.
5. Add a regression test if none exists.
6. Document in `artifacts/debugging-notes.md`:

```markdown
## Issue N — [short title]

### Problem
### How I Investigated
### How AI Helped
### What I Validated
### Final Fix
```

7. Log this session in `artifacts/ai-prompts/debugging.md`.

## Output Checklist

- [ ] Issue reproduced and fixed
- [ ] Regression test added (if applicable)
- [ ] `artifacts/debugging-notes.md` updated
- [ ] `artifacts/ai-prompts/debugging.md` entry added
