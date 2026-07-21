# Specification - harden-numeric-boundaries

## Current Behavior

JSON parsing rejects invalid and non-finite decimals but accepts finite extreme
exponents. Temperature field limits are not enforced by the JSON model, and
Pydantic integer coercion lets `CargaDTO.quantidade=True` become `1`.
Load quantity has no operational maximum, and distinct unsafe Decimal values
can share the same partial signature marker.

## Expected Behavior

All external decimal fields reject unsafe magnitude or representation before
state mutation, normalization, calculation or fixed formatting. Normal numeric
strings and canonical JSON remain compatible. Temperature accepts only the
inclusive interval from -50 to 100, and load quantity rejects booleans.
Load quantity also uses one inclusive operational ceiling, and an explicitly
invalid signature can never classify results as current.

## Acceptance Criteria

- [x] Phase branch, base commit and clean initial tree are confirmed.
- [x] Shared Decimal policy classifies invalid, non-finite, unsafe, non-positive
  and field-range failures.
- [x] Policy checks significant digits, exponent, adjusted exponent and fixed
  representation length without large allocation.
- [x] Every persisted decimal field rejects audited extreme values with its
  field path.
- [x] Temperature boundaries are shared and enforced before state application.
- [x] Invalid JSON preserves project, results and generated signature.
- [x] `CargaDTO` rejects `True` and `False` without global strict mode.
- [x] Canonical numeric strings, textual enums and complete round-trip remain
  supported.
- [x] Focused tests pass.
- [x] Complete quality gates pass with 834 tests after the blocking follow-up.
- [x] Load quantity has one non-normative maximum across JSON, DTO, entity,
  Streamlit flow and widget.
- [x] Maximum quantity completes every existing derived output with the largest
  accepted unit power.
- [x] Unsafe Decimal markers use incremental SHA-256 over sign, exponent and all
  digits.
- [x] Invalid signatures never classify results as current, even when equal.
- [x] Rejected quantity import preserves project, result and prior signature.
- [ ] Human review approves the diff before commit.

## Errors

Validation errors must be controlled, field-specific and free of raw traceback.
Extreme values must be rejected without materializing their fixed expansion.
Quantity errors must identify the load quantity field without rendering the
rejected integer in full.

## Compatibility

`schema_version` remains 1.0. Existing valid JSON formatting and enum values do
not change. The policy applies at external boundaries and does not redefine
electrical or normative domain limits.

## Non-Functional Requirements

- No dependency or lockfile changes.
- Deterministic signatures without timestamp, UUID or randomness.
- No engineering engine or report-rule changes.
- No commit, push, merge or deploy during implementation.
