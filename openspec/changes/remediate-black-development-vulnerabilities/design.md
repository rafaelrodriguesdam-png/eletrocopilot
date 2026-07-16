# Design - remediate-black-development-vulnerabilities

## Affected Files

- File: `pyproject.toml`
- File: `uv.lock`
- File: `docs/fase-22c2a1.md`
- File: `docs/index.md`
- File: `docs/roadmap.md`
- File: `mkdocs.yml`
- File: `openspec/changes/remediate-black-development-vulnerabilities/proposal.md`
- File: `openspec/changes/remediate-black-development-vulnerabilities/design.md`
- File: `openspec/changes/remediate-black-development-vulnerabilities/specification.md`
- File: `openspec/changes/remediate-black-development-vulnerabilities/tasks.md`

Temporary evidence files are stored under
`work/security-audit/fase-22c2a1/`, which is ignored by Git.

## Flow

1. Read governance, Fase 22C.1 audit evidence and current dependency files.
2. Record initial branch, status, tool versions and dependency versions.
3. Run baseline validation before changing dependencies.
4. Pin Black to `26.3.1` in `pyproject.toml`.
5. Run targeted lock update for Black only.
6. Compare package versions before and after.
7. Sync from the frozen lockfile.
8. Run post-update validations.
9. Export requirements and run four `pip-audit` scans.
10. Document results and remaining open findings.

## Data and States

State transition:

- `DEP-001` starts open.
- `DEP-001` becomes corrected only if Black is 26.3.1, scanners no longer
  report the two Black findings, and quality gates pass.
- `DEP-002` remains open.
- `OPS-GH-001` remains open.

## Architecture

This phase changes only the development dependency graph and documentation. It
does not touch product layers or engineering behavior.

## Alternatives Considered

- Updating to latest Black: rejected to minimize changes.
- Updating all dev dependencies: rejected because this phase targets only
  `DEP-001`.
- Formatting files with Black 26.3.1: rejected unless approved in a separate
  phase.

## Risks

- Lockfile churn from unrelated packages.
- False confidence if scanner results are not checked after the update.
- Local validation on Python 3.14.6 may differ from CI Python 3.13.

## Reversal Plan

Revert `pyproject.toml`, `uv.lock`, the Fase 22C.2a.1 documentation and MkDocs
navigation updates. No source or test migration is expected.
