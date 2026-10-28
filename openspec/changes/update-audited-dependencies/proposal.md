# Proposal — EC-02

## Problem and Scope
The October audit identified advisories affecting locked runtime and development packages. Prepare a separate dependency-only change, using compatible published releases and the supported resolver. Preserve deterministic application behavior, imports, AppTest flows and documentation build.

## Approval
The user's 2026-10-28 "Ok, faça" approves the dependency remediation recommended alongside EC-01. This authorizes local implementation and validation, not Git mutations or deployment. Base main: 34dd8ff2f6a7ad9707e1e42ac625dc8b5cac1999. Proposed separate branch: fix/audited-dependencies.

## Out of Scope
Electrical rules, input schemas, unrelated UI fixes and forced incompatible installs. EC-01 remains a separate diff.
