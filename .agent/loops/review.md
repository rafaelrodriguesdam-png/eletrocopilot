# Review Loop

## Trigger

Implementation claims to be complete.

## Objective

Review the real diff without editing files.

## Inputs

- Specification.
- `git diff`.
- Tests and validation output.
- Documentation updates.

## Permissions

- Read files.
- Run read-only Git commands.
- Run tests if needed.

## Prohibitions

- Do not edit files.
- Do not stage or run `git add`.
- Do not commit.
- Do not merge.
- Do not rebase.
- Do not checkout or switch.
- Do not restore.
- Do not reset.
- Do not clean.
- Do not stash.
- Do not push.
- Do not deploy.

## Cycle

1. Read the specification.
2. Inspect `git status` and `git diff`.
3. Map requirement to test.
4. Check APIs, scope and invariants.
5. Check snapshots and docs.
6. Check security notes and reversal path.
7. Classify the result.

## Checks

- Real diff matches stated scope.
- Tests cover critical behavior.
- Architecture invariants remain valid.
- Security concerns are separated from assumptions.

## Stop Rule

Stop after classification or when information is insufficient.

## Final States

- APROVADO.
- MICROCORRECAO NECESSARIA.
- BLOQUEADO.
- INFORMACAO INSUFICIENTE.

## Required Output

Findings first, then questions, risk notes and recommendation.
