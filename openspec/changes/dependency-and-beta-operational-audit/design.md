# Design - dependency-and-beta-operational-audit

## Affected Files

- File: `docs/fase-22c1.md`
- File: `docs/index.md`
- File: `docs/roadmap.md`
- File: `mkdocs.yml`
- File: `openspec/changes/dependency-and-beta-operational-audit/proposal.md`
- File: `openspec/changes/dependency-and-beta-operational-audit/design.md`
- File: `openspec/changes/dependency-and-beta-operational-audit/specification.md`
- File: `openspec/changes/dependency-and-beta-operational-audit/tasks.md`

Raw audit files are temporary and remain in `work/security-audit/`, which is
ignored by Git.

## Flow

1. Confirm branch and Git state.
2. Read governance, audit, dependency, CI and Streamlit configuration files.
3. Export production and full dependency requirement files from `uv.lock`.
4. Run isolated `pip-audit` for production and full sets using PyPI and OSV
   sources.
5. Interpret exit codes without applying fixes.
6. Inspect tracked files for secret hygiene.
7. Inventory repository size, large files and generated artifacts.
8. Document GitHub and Streamlit Cloud checklists with local or visual status.
9. Record findings and recommendations for future phases.
10. Run documentation validation only.

## Data and States

No product data is created or persisted. Temporary audit inputs and outputs are
stored only under `work/security-audit/`.

Finding states:

- aberto;
- aceito;
- inconclusivo;
- nao aplicavel.

Checklist states:

- confirmado localmente;
- pendente de confirmacao visual;
- problema encontrado;
- nao aplicavel.

## Architecture

The phase does not touch the product architecture. It documents dependencies and
operations around the beta. It preserves the separation between audit,
implementation and remote configuration.

## Alternatives Considered

- Updating vulnerable packages immediately: rejected because compatibility must
  be reviewed in a separate corrective phase.
- Adding `pip-audit` to project dependencies: rejected because this phase is
  read-only and temporary tooling is enough.
- Enabling GitHub or Streamlit settings automatically: rejected because those
  require human account-level confirmation.

## Risks

- False positives in broad secret keyword scanning.
- OSV duplicate records inflating raw vulnerability counts.
- Local environment differences between Windows, CI Linux and Streamlit Cloud.
- Future dependencies or config fields not covered by this audit.

## Reversal Plan

Remove `docs/fase-22c1.md`, the OpenSpec change directory and the navigation
entries in `docs/index.md`, `docs/roadmap.md` and `mkdocs.yml`. No source,
test, dependency, CI or remote configuration reversal should be necessary.
