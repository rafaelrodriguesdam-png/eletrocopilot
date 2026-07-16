# Specification - dependency-and-beta-operational-audit

## Current Behavior

The project has AppSec findings and mitigations for CSV, JSON, Markdown and
unexpected error presentation, but it does not yet have a dedicated dependency
and operational inventory for the private beta.

## Expected Behavior

The project documents a reproducible, read-only dependency and operational audit.
The audit records exact tools, commands, dependency sets, scanner results,
secret-hygiene checks, repository inventory, GitHub checklist, Streamlit Cloud
checklist, limitations and follow-up findings.

## Acceptance Criteria

- [x] Branch and initial Git state are checked.
- [x] Required governance, audit, dependency, CI and configuration files are
  read.
- [x] Production dependencies are inventoried.
- [x] Development dependencies are inventoried.
- [x] Total resolved packages are recorded.
- [x] `pip-audit` runs in an isolated temporary tool environment.
- [x] Production dependency results are recorded for PyPI and OSV sources.
- [x] Full dependency results are recorded for PyPI and OSV sources.
- [x] Exit code 1 from `pip-audit` is interpreted as vulnerabilities found
  rather than a tool crash.
- [x] Secret hygiene is inspected without printing potential secret values.
- [x] GitHub and Streamlit Cloud items that need account access are marked as
  pending visual confirmation.
- [x] Findings use stable identifiers only where a problem or review item
  exists.
- [x] No dependency, source, test, CI or remote configuration change is made.

## States

- Not audited.
- Audited with no known vulnerabilities in production sources consulted.
- Development-only finding open.
- Operational checklist item pending visual confirmation.
- Operational/documental finding open.

## Errors

If a scanner fails for network, resolution or compatibility reasons, the result
must be documented as inconclusive. It must not be represented as clean.

If a real secret is suspected, the audit must stop and request human handling
without printing or copying the secret.

## Compatibility

The phase is documentation-only. It is compatible with the existing beta,
existing CI, existing dependencies and existing Streamlit configuration.

## Non-Functional Requirements

- No Git write operation.
- No dependency update.
- No remote configuration change.
- No generated audit artifact committed.
- Documentation must build with MkDocs.
- Findings must distinguish fact, applicability, certainty and recommendation.
