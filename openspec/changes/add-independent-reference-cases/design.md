# Design - add-independent-reference-cases

## Structure

```text
tests/reference_cases/
  __init__.py
  fixture_contract.py
  fixtures/reference_cases.json
  test_reference_cases.py
```

The JSON fixture is the reviewable source of inputs and fixed expectations.
The test-only contract rejects malformed or nondeterministic content. Executors
translate fixture inputs into existing domain objects and call the real engine
only for observed results.

## Independence Boundary

- Expected values are literal Decimal strings in the fixture.
- Formulas and manual substitutions are recorded as documentation.
- Production constants are not imported to calculate expected values.
- Engine results never rewrite fixtures.
- Parameters copied from existing policies include repository origins.

## Ledger Boundary

Each expectation contains only `ledger`, `formula`, `rule_code`, `rule_source`,
`result` and `input_values`. A step is selected by the stable formula expression
and applied rule code/source, with exactly one match required. Assertions then
cover inputs, result and non-empty technical justification. Tuple position,
UUIDs, timestamps and non-contractual visual text are excluded.

## Selected Coverage

Eight cases cover specific-load multiplication and aggregation, lighting, TUG
quantity and power, apparent current, one composed environment-to-current flow
and the accepted maximum load quantity.

Conductors are excluded because the default policy is blocked. Voltage drop and
breakers are excluded because no calculation exists.

## Review Lifecycle

The allowed statuses are `pending_human_review`, `human_reviewed` and
`approved_as_project_reference_case`. The eight cases in this implementation
use `human_reviewed` after internal review. The formal approval state remains
distinct and unused. Review does not imply certification or official normative
validation.

## Operational Boundary Observation

The maximum-quantity case imports `MAX_LOAD_QUANTITY` only to report the
observed policy boundary as metadata. The expected arithmetic remains the
independent literal derivation `0.001 * 1000000 = 1000`; the production constant
does not derive that expected result.

## Future Reuse

Fase 23H may reuse these cases after implementing fingerprints. Fase 23G does
not calculate or validate fingerprints.
