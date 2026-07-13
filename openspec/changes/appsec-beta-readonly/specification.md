# Specification - appsec-beta-readonly

## Current Behavior

The project has beta-readiness tests and security documentation, but no formal
AppSec audit phase for the remote beta.

## Expected Behavior

A future audit will be read-only and will classify each finding as applicable or
not applicable. It will not attack the remote app and will not correct files
automatically.

## Acceptance Criteria

- [ ] Audit checks JSON size limits.
- [ ] Audit checks environment and load count limits.
- [ ] Audit checks text length limits.
- [ ] Audit checks CSV Formula Injection.
- [ ] Audit checks Markdown injection.
- [ ] Audit checks `unsafe_allow_html`.
- [ ] Audit checks secrets and local configuration files.
- [ ] Audit checks dependency risks at a high level.
- [ ] Audit checks traceback exposure.
- [ ] Audit checks personal data guidance.
- [ ] Audit checks session isolation.
- [ ] Audit checks Community Cloud configuration manually.
- [ ] Every confirmed finding is reproducible.
- [ ] Every recommendation is separated from facts and hypotheses.

## States

- Not audited.
- Finding suspected.
- Finding confirmed.
- Not applicable.
- Needs human review.

## Errors

If the audit needs credentials, destructive payloads or external account access,
it must stop and request human decision.

## Compatibility

The audit must not change product behavior.

## Non-Functional Requirements

The audit must be safe, reproducible, documented and reviewed before correction.
