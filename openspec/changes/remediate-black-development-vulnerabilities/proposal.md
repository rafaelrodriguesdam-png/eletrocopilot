# Proposal - remediate-black-development-vulnerabilities

## Problem

The Fase 22C.1 dependency audit found two development-only vulnerabilities in
Black 25.12.0:

- PYSEC-2026-2121, fixed in 26.3.1.
- PYSEC-2026-2120, fixed in 26.3.0.

The project should remediate only `DEP-001` without updating unrelated
dependencies.

## Motivation

Black is part of the development and CI toolchain. Keeping the update targeted
reduces compatibility risk and preserves the reproducibility of the beta.

## Expected Result

Black is pinned to `26.3.1`, the lockfile changes only for Black, quality gates
continue passing, and the follow-up dependency audit no longer reports the two
Black findings.

## Scope

- In scope:
  - Change the direct Black declaration in `pyproject.toml`.
  - Run `uv lock --upgrade-package black==26.3.1`.
  - Sync from the frozen lock.
  - Run baseline and post-update validations.
  - Run production and full dependency audits with PyPI and OSV sources.
  - Document the phase.

## Out of Scope

- Updating Pytest.
- Creating `SECURITY.md`.
- Updating production dependencies.
- Changing source code, tests, CI, Streamlit, calculations, domain logic, JSON,
  CSV, error handling or Markdown report behavior in the product.
- Running Black in formatting mode.
- Commit, push, merge, integration or deploy.

## Risks

- Black 26.3.1 could require formatting changes.
- The lock command could update unrelated packages.
- Scanner output could still report the old Black findings.
- Local Python 3.14.6 validation does not replace CI validation on Python 3.13.

## Required Approval

Human approval is required before commit, push, integration, Pytest remediation,
`SECURITY.md` creation or any scope expansion.
