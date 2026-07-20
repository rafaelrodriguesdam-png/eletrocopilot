# Design - raise-streamlit-minimum-version

## Affected Files

- `pyproject.toml`
- `uv.lock`
- `docs/fase-22c2c.md`
- `docs/index.md`
- `docs/roadmap.md`
- `mkdocs.yml`
- `openspec/changes/raise-streamlit-minimum-version/proposal.md`
- `openspec/changes/raise-streamlit-minimum-version/specification.md`
- `openspec/changes/raise-streamlit-minimum-version/design.md`
- `openspec/changes/raise-streamlit-minimum-version/tasks.md`

## Flow

1. Confirm branch, base commit, clean tree and effective tool versions.
2. Run the complete baseline with the explicit local uv executable.
3. Change only the Streamlit minimum in `pyproject.toml`.
4. Use `uv lock --check` to determine whether lock metadata is stale.
5. Run `uv lock` without upgrade flags only when required.
6. Compare every package name and version with `HEAD:uv.lock`.
7. Stop if any package version changes.
8. Add phase and OpenSpec documentation.
9. Repeat every quality gate and inspect the complete diff.
10. Stop for human review before commit.

## Data and States

- Declared requirement: `>=1.36,<2.0` to `>=1.54.0,<2.0`.
- Resolved Streamlit: remains 1.59.0.
- Locked entries: remain 85.
- Package version changes: none allowed.
- Effective uv executable: local runtime, observed as 0.11.28.

## Architecture

This phase changes dependency compatibility metadata and documentation only. It
does not change runtime behavior or any application layer.

## Alternatives Considered

- Upgrading Streamlit: rejected because 1.59.0 is already compatible.
- Running a general dependency upgrade: rejected because unrelated churn is
  prohibited.
- Editing `uv.lock` manually: rejected in favor of uv-generated metadata.
- Ignoring the stale lockfile: rejected because frozen installs require
  consistent project metadata.

## Risks

- Resolver churn despite a compatible locked version.
- Tool-version discrepancy between expected and observed uv.
- False confidence from passing tests on local Python 3.14.6 only.
- Treating a compatibility floor as a security guarantee.

## Reversal Plan

Restore the previous Streamlit requirement in `pyproject.toml`, regenerate the
lock metadata without upgrades, and remove the phase documentation entries. No
source or test reversal is required.
