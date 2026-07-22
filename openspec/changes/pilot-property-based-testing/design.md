# Design - pilot-property-based-testing

## Affected Files

- `pyproject.toml`
- `uv.lock`
- `tests/property_based/__init__.py`
- `tests/property_based/strategies.py`
- `tests/property_based/test_numeric_properties.py`
- `docs/fase-23e.md`
- `docs/index.md`
- `docs/roadmap.md`
- `mkdocs.yml`
- this OpenSpec change

## Strategy Design

The Decimal strategy combines an integer coefficient and decimal scale, then
passes the result through `validate_positive_safe_decimal`. Quantity is bounded
directly by `MAX_LOAD_QUANTITY`. Project strategies compose the real immutable
Streamlit input models and the existing enums.

These ranges are computational envelopes. They do not encode electrical design
limits or requirements from ABNT NBR 5410.

## Property Design

1. Build real domain loads, aggregate them in original and reversed order, and
   compare technical results and a canonical ledger fingerprint.
2. Build real project input models, export and import with the production JSON
   adapters, and compare both the model and canonical serialization.
3. Execute the production orchestration flow and inspect finite numeric values,
   ledger data, JSON, CSV, chart adapters and report output sizes.

## Performance Budget

- Order invariance: 40 examples, lists with at most five loads.
- JSON round-trip: 40 examples, at most three loads.
- Complete flow: 20 examples, one or two loads, with a focused 500 ms deadline.

The complete flow initially took 259.68 ms once and 17.18 ms when replayed,
triggering a timing-only `FlakyFailure` against the 200 ms default. Its focused
500 ms deadline remains enabled and covers the extra JSON, CSV, chart and report
adapters. The other properties keep the default deadline. The chosen total of
100 examples keeps the pilot useful while limiting CI cost.

## Architecture

All generated-data logic and assertions live under `tests/`. Tests import the
real safety policy, models, domain entities and application adapters. No
property implementation is added to `src/`, and no alternative calculation
engine is created in tests.

## Alternatives Considered

- Generate arbitrary Decimal values and filter them: rejected due to excessive
  invalid examples and divergence from the project policy.
- Use float strategies: rejected to preserve canonical Decimal input.
- Add a global Hypothesis profile: deferred because three local settings are
  clearer for this pilot.
- Replace explicit tests: rejected because generated testing serves a different
  purpose.
- Add Pint: rejected as unrelated to the test pilot and unnecessary for the
  current Value Objects.

## Reversal Plan

Remove the property-test directory, phase/OpenSpec documentation, Hypothesis
from the development group and regenerate the lockfile without upgrades. No
production code reversal is required.
