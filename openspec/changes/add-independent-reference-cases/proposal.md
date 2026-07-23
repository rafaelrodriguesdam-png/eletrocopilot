# Proposal - add-independent-reference-cases

## Problem

The project has unit, integration, snapshot and property-based tests, but it
does not yet have a small versioned set of fixed results whose derivations are
explicitly reviewable without running the production engine.

## Expected Result

- Six to ten deterministic reference cases stored in readable JSON.
- Fixed expected values derived before engine execution.
- Regression tests against existing production calculations.
- Stable Calculation Ledger assertions.
- Fixture integrity checks and human-review status.
- Documentation of selected and rejected capabilities.

## Scope

- Add test-only fixture models and regression tests.
- Cover arithmetic, aggregation, lighting/TUG policy, current, a composed flow
  and one accepted operational boundary.
- Document methodology, limitations and future reuse in Fase 23H.

## Out of Scope

- Production source, dependencies, JSON, Streamlit or Ledger changes.
- New electrical or normative rules.
- RulesetManifest, fingerprints, hashes, public JSON Schema or migrations.
- Conductors without authorized data, voltage drop, protections or phases.
- Official verification or complete NBR 5410 compliance.

## Required Approval

The eight derivations, fixture diff and test mapping received internal human
review. Cases use `human_reviewed`; this is not certification, official
normative validation or `approved_as_project_reference_case`. Formal project
reference approval remains a separate state and is not used in this phase.
