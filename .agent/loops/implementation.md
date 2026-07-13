# Implementation Loop

## Trigger

Approved specification.

## Objective

Implement one task at a time with focused validation.

## Inputs

- `AGENTS.md`.
- Approved specification.
- Current branch.
- Related source, tests and docs.

## Permissions

- Edit files in the current branch.
- Run tests and read-only commands.

## Prohibitions

- No Git write action without specific human approval.
- No staging or `git add`.
- No commit.
- No merge.
- No rebase.
- No checkout or switch.
- No restore.
- No reset.
- No clean.
- No stash.
- No push.
- No deploy.
- No scope expansion.

## Cycle

1. Read `AGENTS.md`.
2. Read the specification.
3. Select one incomplete task.
4. Review existing code and tests.
5. Implement the smallest change.
6. Run the focused test.
7. Record the result.
8. Move to the next task only after verification.

## Checks

- Requirement mapped to test.
- Focused test result.
- No unrelated files changed.
- No weakened validation.

## Stop Rule

Stop when all tasks are complete, a block appears, a security issue appears, a
human decision is needed or the requested work leaves scope.

## Final States

- COMPLETED.
- BLOCKED.
- NEEDS HUMAN DECISION.
- OUT OF SCOPE.

## Required Output

Report completed tasks, files changed, validations and any unresolved risk.
