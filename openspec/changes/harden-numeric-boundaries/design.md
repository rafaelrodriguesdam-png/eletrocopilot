# Design - harden-numeric-boundaries

## Components

- `domain/numeric_safety.py`: pure coercion, classification and safe fixed-size
  estimation.
- Application DTOs: external numeric contracts and boolean quantity guard.
- JSON adapter: Pydantic validators, field paths and canonical serializer.
- Streamlit flow: structured input issues and bounded deterministic signature.
- Installation criteria: shared temperature interval as defense in depth.
- Streamlit app: shared interval used by the temperature widget.
- Load quantity policy: pure inclusive operational ceiling shared by every
  boundary, with the widget limit used only as UX support.

## Operational Bounds

- at most 28 significant digits;
- stored exponent from -39 to 12;
- adjusted exponent from -12 to 12;
- at most 64 estimated fixed characters.

These bounds match the current Decimal precision, bound fixed output, reject the
audited attacks and allow multiplication plus two-decimal quantization of the
largest accepted inputs without Decimal exceptions. They are not NBR 5410
values.

The declared load quantity interval is `1..1_000_000`. It is an operational
input bound, not a residential demand rule or an NBR 5410 value. The ceiling
keeps the largest accepted unit power and the existing structural load limits
inside the formatting, Decimal and float envelopes exercised by the complete
flow.

## Validation Flow

1. Parse a supported scalar without accepting boolean values.
2. Reject invalid or non-finite Decimal values.
3. Inspect coefficient and exponent metadata without fixed formatting.
4. Reject unsafe operational representation.
5. Apply positivity or field-specific range validation.
6. Convert Pydantic errors to the existing structured Streamlit issue path.
7. Apply imported input to session state only after complete validation.

## Signature and Serialization

Accepted values keep the existing fixed JSON representation. The signature
normalizes only after the safety check. An unsafe widget value is represented by
a short SHA-256 marker built incrementally from sign, exponent and every digit,
without allocating a fixed representation. The project signature also stores
explicit validity; equality alone can never make an unsafe current input fresh.

## Alternatives Rejected

- Global `ConfigDict(strict=True)`: breaks existing textual enum input and
  canonical numeric strings.
- Rejecting every numeric string: breaks the project's own JSON round-trip.
- Applying the external bound to all Value Objects: incorrectly constrains
  derived calculation results.
- Formatting first and checking length later: permits memory amplification.

## Reversal Plan

Remove the shared policy integrations and their tests, restore the former JSON
parser, signature and temperature literals, then remove phase documentation.
No data migration is required because the JSON schema and valid representation
are unchanged.
