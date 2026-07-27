# Proposal - implement-ruleset-manifest-and-fingerprints

## Problem

The project has deterministic calculations, a broad policy version and
independent reference cases, but it cannot yet identify the exact effective
rules payload, engine build or logical calculation inputs with stable digests.

## Motivation

ADR 0009 requires reproducible identities before provenance can safely be
integrated into persistence, Ledgers or user-facing reports. Fase 23G provides
eight independently reviewed cases that can now protect this contract.

## Expected Result

- Immutable `RulesetManifest`, engine provenance and calculation fingerprint.
- Private immutable canonical ruleset snapshot with fresh public inspection
  payloads.
- Project-specific canonical format version 1 with SHA-256.
- Residential effective rules payload through apparent current.
- Stable regression digests for all eight Fase 23G cases.
- Isolated byte-exact `report_file_hash`.
- No change to existing calculations, results or public data formats.

## Scope

- Add generic provenance primitives under `engineering/provenance`.
- Materialize only residential rule knowledge under `standards/nbr5410`.
- Compose Domain project inputs, engine provenance and the Standards manifest
  in `engineering/provenance/residential.py`.
- Add focused unit and reference-case regression tests.
- Document contracts, exclusions and limitations.

## Out of Scope

- Calculation Ledger, JSON 1.0, Streamlit, CSV, existing reports or snapshots.
- Conductor selection and its blocked parameter policy.
- Public JSON Schema, migrations, cache or database persistence.
- Unicode normalization or RFC 8785.
- New electrical or normative rules.
- Certification or complete NBR 5410 compliance.

## Risks

- A payload omission could leave an effective behavior outside the ruleset hash.
- Treating visual order as technical, or vice versa, could destabilize identity.
- A hash may be misinterpreted as proof of correctness or compliance.
- A ruleset could change without a corresponding version-governance update.

## Required Approval

Human review must inspect the effective payload, exclusions, fixed regression
digests and complete diff before any commit or integration.
