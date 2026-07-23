# Specification - add-independent-reference-cases

## Acceptance Criteria

- [x] The branch starts clean from synchronized `main` and `origin/main`.
- [x] Existing deterministic capabilities and exclusions are inventoried.
- [x] The fixture contains between six and ten stable cases.
- [x] Every case has explicit inputs, expected values, derivation and formula.
- [x] Policy cases identify parameter sources and repository references.
- [x] Expected numeric values are fixed Decimal strings.
- [x] Regression tests call the real engine only for observed values.
- [x] At least one arithmetic, aggregation, current, policy, composed and
  accepted-boundary case exists.
- [x] Ledger checks select exactly one step by formula and rule code/source,
  without tuple indexes, UUIDs, timestamps or visual text snapshots.
- [x] Duplicate IDs, missing fields, invalid Decimals, empty derivations,
  missing formulas/references, malformed Ledger expectations, invalid statuses,
  timestamps and absolute paths are rejected.
- [x] All eight cases use `human_reviewed` after internal review.
- [x] No production source, dependency or engineering rule changes.
- [x] Focused and complete quality gates pass.
- [x] Human review checks every derivation before commit.

## Compatibility

The suite adds regression evidence without replacing existing unit,
integration, property-based or snapshot tests. No runtime behavior changes.

## Failure Messages

Observed-result and Ledger divergences must include the stable `case_id`.
Fixture validation failures must identify the violated field or invariant.

## Review Semantics

`human_reviewed` and `approved_as_project_reference_case` are internal project
states. They do not mean officially verified, certified or normatively valid.
The latter is a distinct formal-reference state and is not used in this phase.

## Validation Evidence

- 21 focused tests passed after the direct-review corrections.
- 858 tests passed in the complete suite.
- Black, Ruff and MyPy passed before documentation-only result recording.
- MkDocs strict, Git whitespace checks and the project Git verifier passed.
- Protected production, dependency, CI and Streamlit paths have empty diffs.
- Internal human review of all eight derivations is complete.
