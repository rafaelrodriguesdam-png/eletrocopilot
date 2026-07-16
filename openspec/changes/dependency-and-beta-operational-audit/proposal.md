# Proposal - dependency-and-beta-operational-audit

## Problem

The private beta now has a broader operational surface: Python dependencies,
GitHub private repository settings, CI, Streamlit Community Cloud configuration
and temporary audit artifacts. The project needs a reproducible read-only audit
before widening beta usage.

## Motivation

Dependency and operational findings must be separated from fixes. Updating
packages or enabling remote security settings without a reviewed phase could
hide compatibility risks or create configuration drift.

## Expected Result

Produce a documentation-only audit that inventories dependencies, records
pip-audit results for production and full dependency sets, checks tracked files
for secret hygiene, lists GitHub and Streamlit Cloud items requiring visual
confirmation, and opens findings for future phases when needed.

The correct production conclusion is limited to:

"Nenhuma vulnerabilidade conhecida foi encontrada pelas fontes consultadas na
data da auditoria."

## Scope

- In scope:
  - Read `pyproject.toml`, `uv.lock`, `.gitignore`, Streamlit config and CI.
  - Export temporary requirements into `work/security-audit/`.
  - Run isolated `pip-audit` through `uv tool run`.
  - Compare production and full dependency sets.
  - Inspect tracked files for secret hygiene without printing secrets.
  - Document GitHub and Streamlit Cloud checklists for human verification.
  - Create OpenSpec and MkDocs documentation.

## Out of Scope

- Updating dependencies or versions.
- Editing `pyproject.toml` or `uv.lock`.
- Adding scanners, Dependabot config, GitHub settings or Streamlit settings.
- Changing source code, tests, CI, JSON, CSV, error handling, calculations or
  domain logic.
- Changing Markdown report generation, rendering or protection in the product.
- Deploy, commit, push, merge, checkout or any Git write action.

## Risks

- Overstating scanner results as complete security assurance.
- Treating development-only findings as runtime beta vulnerabilities.
- Hiding scanner failures as clean results.
- Accidentally committing temporary audit files from `work/security-audit/`.

## Required Approval

Human approval is required before any dependency update, remote configuration
change, new security tool, deploy, commit or push.
