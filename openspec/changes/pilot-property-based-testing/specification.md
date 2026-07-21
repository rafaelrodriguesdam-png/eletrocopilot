# Specification - pilot-property-based-testing

## Current Behavior

The project has 834 traditional tests and no property-based testing dependency.

## Expected Behavior

The development environment includes Hypothesis, while production dependencies
and code remain unchanged. Three deterministic contracts are explored through
safe generated inputs with standard shrinking and reproducibility behavior.

## Acceptance Criteria

- [x] Branch, base commit and initial clean tree are confirmed.
- [x] Existing numeric contracts and equivalent traditional tests are reviewed.
- [x] Hypothesis is declared only in the development group.
- [x] Lockfile adds only Hypothesis and its indispensable transitive dependency.
- [x] Decimal and quantity strategies use imported project safety contracts.
- [x] Lists and example counts are bounded for CI.
- [x] Specific-load aggregation is invariant under reversed input order.
- [x] Canonical JSON round-trip preserves valid project inputs.
- [x] Accepted inputs produce finite bounded outputs through a representative flow.
- [x] Focused properties pass with 100 generated examples.
- [x] Complete quality gates pass.
- [ ] Human review approves the complete diff before commit.

## States

- Baseline inspected.
- Development dependency added.
- Strategies implemented.
- Focused properties passed.
- Complete validation passed with 837 tests.
- Human review pending.

## Errors

Stop if unrelated dependencies change, generated data violates project safety
contracts, a test hides failures, or a property requires a production change.

## Compatibility

Traditional explicit tests remain the compatibility authority. Property tests
add exploratory evidence without replacing boundary, regression, message,
normative or Streamlit AppTests.

## Non-Functional Requirements

- No `random`, `strategy.example()`, global seed or broad exception handling.
- Preserve default Hypothesis deadlines except for the representative full-flow
  property, whose observed cold-run variability justifies a documented 500 ms
  deadline without disabling timing control.
- Keep lists and example counts moderate.
- No Git write action or deploy.
