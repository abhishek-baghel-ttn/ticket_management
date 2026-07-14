---
name: testing
description: Guides test writing and test result documentation. Use when writing pytest tests, running test suites, or documenting test coverage and results.
---

# Testing

## When to Use

- Writing new tests for features or bug fixes
- After implementation, before committing
- Documenting test runs and coverage

## Workflow

1. Read `artifacts/test-strategy.md` for scope.
2. Follow `03-testing.mdc` conventions.
3. Priority: state-machine integration tests (valid + invalid transitions).
4. Write tests by category:
   - API (status codes, auth, response shape)
   - Service (business rules)
   - Serializer (validation)
   - Permission (401/403 for unauthenticated)
5. Run `make test`; fix failures before proceeding.
6. Update `artifacts/test-results.md` with run summary.
7. Log this session in `artifacts/ai-prompts/testing.md`.

## Test Strategy Template

Ensure `artifacts/test-strategy.md` covers:

- Test scope
- Unit / API / integration / edge case tests
- Tests not covered (and why)

## Output Checklist

- [ ] Tests written and passing
- [ ] State-machine tests included (if status changes involved)
- [ ] `artifacts/test-results.md` updated
- [ ] `artifacts/ai-prompts/testing.md` entry added
