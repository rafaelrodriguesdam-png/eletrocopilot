# Proposal - raise-streamlit-minimum-version

## Problem

The project declares `streamlit>=1.36,<2.0`, while the controlled compatibility
floor for this phase is Streamlit 1.54.0. The resolved package is already
Streamlit 1.59.0.

## Motivation

Aligning the declared minimum with the supported baseline makes installation
requirements explicit without performing an unrelated dependency upgrade.

## Expected Result

`pyproject.toml` and the project metadata in `uv.lock` declare
`streamlit>=1.54.0,<2.0`. Streamlit remains resolved at 1.59.0, no package
version changes, and all quality gates continue passing.

## Scope

- Change only the direct Streamlit minimum requirement.
- Update lockfile metadata only if required by `uv lock --check`.
- Compare every locked package version before and after.
- Document baseline, final validation and limitations.
- Update documentation discovery and MkDocs navigation.

## Out of Scope

- Upgrading Streamlit or any unrelated dependency.
- General lockfile update.
- Source code, test, CI, interface, calculation, JSON, CSV or report changes.
- Claiming a vulnerability remediation.
- Commit, push, merge, integration or deploy.

## Risks

- Lockfile resolution changing unrelated packages.
- Confusing a minimum requirement change with a package upgrade.
- Overstating the change as a security remediation.
- Hiding the observed uv version discrepancy.

## Required Approval

Human approval is required before commit or integration. Stop if any package
version changes or if source, test, CI or deployment scope becomes necessary.
