# Design - appsec-beta-readonly

## Affected Files

Future audit documentation and tests may be added in a dedicated phase. This
pilot does not change production files.

## Flow

1. Read AGENTS.md and this specification.
2. Inspect local source, tests and docs.
3. Use only local or authorized temporary reproductions.
4. Classify each vector as applicable, not applicable or needs review.
5. Produce findings with reproduction steps.
6. Wait for human approval before corrections.

## Data and States

No production data is accessed. Only fictitious examples and local test data are
allowed.

## Architecture

The audit should inspect boundaries: presentation, JSON, CSV, reports,
dependencies and deployment documentation. It must not alter engineering
calculations.

## Alternatives Considered

- Automated external scanning: rejected because it could attack the beta.
- Immediate fixes during audit: rejected to keep audit separate from
  implementation.

## Risks

- Overstating unconfirmed findings.
- Missing future input fields if the audit checklist is not updated.

## Reversal Plan

Remove the future audit documents and tests if the phase is rejected. No product
behavior should need reversal.
