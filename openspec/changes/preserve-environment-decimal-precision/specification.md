# Specification — EC-03

## Acceptance Criteria
- P1: Importing a valid high-precision environment and saving its editor without changes, or changing only the name, preserves original area/perimeter Decimal values and load data exactly.
- P2: Regeneration preserves the minimum outlet count at both sides of a rounding boundary. JSON export/import preserves those measurements without rounding and keeps schema 1.4.
- P3: An actual numeric edit replaces only the edited measurement using the existing conversion/validation contract. The other measurement keeps its original precision. Cancel preserves the existing project/results.
- P4: Both overview and environments paths are covered. Explain in the editor, only when applicable, that unmodified measurements retain their original precision.
- P5: Existing numerical validation and deterministic freshness behavior remain unchanged; full tests, formatting, lint, typing, strict documentation and whitespace checks pass.

## Limits
Float controls show an approximation. A submitted value numerically identical to the original float approximation is treated as unchanged; the interface cannot distinguish retyping that same approximation from leaving the control alone. This fix prevents data loss, but does not add arbitrary-precision numerical editing. Such editing remains possible through the existing validated JSON input.
