# Design - document-private-security-policy

## Affected Files

Created:

- `SECURITY.md`
- `docs/fase-22c2b.md`
- `openspec/changes/document-private-security-policy/proposal.md`
- `openspec/changes/document-private-security-policy/specification.md`
- `openspec/changes/document-private-security-policy/design.md`
- `openspec/changes/document-private-security-policy/tasks.md`

Updated:

- `docs/index.md`
- `docs/roadmap.md`
- `mkdocs.yml`, only for phase navigation

## Responsibilities

- `SECURITY.md`: operational policy for private vulnerability reporting and
  handling in GitHub.
- `docs/fase-22c2b.md`: historical phase record, decisions, scope and evidence.
- OpenSpec files: reviewable contract for motivation, requirements, design and
  execution.
- Index, roadmap and navigation: discovery and project history only.

The existing `docs/security.md` remains the technical security architecture
document and is not changed.

## Documentation Flow

1. A reporter reads the root policy before sharing vulnerability details.
2. The reporter uses an already agreed private channel.
3. If no channel exists, the reporter requests one without disclosing details.
4. Evidence is minimized, sanitized and based on fictitious data.
5. The project triages and reproduces locally or in an authorized laboratory.
6. Relevant risk may trigger temporary beta containment.
7. A correction uses a dedicated branch, tests and human review.
8. Validation precedes any coordinated disclosure decision.

## Key Decisions

### Root policy instead of replacing technical documentation

GitHub expects a repository security policy, while `docs/security.md` explains
technical architecture. Keeping both avoids mixing reporting governance with
product design.

### Abstract but operational contact instruction

No concrete contact channel exists in the repository. The policy references an
already agreed private channel and provides a safe first-contact fallback
without exposing vulnerability details.

### No legal or commercial commitments

The policy explicitly excludes SLA, guaranteed deadlines, bounty, payment,
24-hour monitoring and legal safe harbor.

### Narrow support window

Only the latest `main` and corresponding private beta are supported. This
matches the academic project's actual maintenance capacity.

## Alternatives Considered

- Inventing a security e-mail: rejected because it would not be operational.
- Using GitHub Issues for reports: rejected because collaborators could receive
  sensitive details beyond need-to-know.
- Adding the root policy directly to MkDocs navigation: rejected because the
  root file is for GitHub; the phase page is the MkDocs documentation entry.
- Promising fixed response times: rejected because the project has no commercial
  support structure.

## Risks and Mitigations

- Ambiguous contact: provide a safe no-detail request when no channel exists.
- Excessive evidence: explicitly prohibit secrets and real data.
- Unauthorized testing: define local and temporary-laboratory boundaries.
- False assurance: state that documentation does not prove complete security.
- Policy drift: list architectural and exposure changes that require review.

## Reversal Plan

Remove the six created files and revert only the entries added to
`docs/index.md`, `docs/roadmap.md` and `mkdocs.yml`. No product or dependency
migration is required.
