# Proposal - harden-numeric-boundaries

## Problem

Finite Decimal values with extreme exponents can cross the JSON boundary and
later fail during fixed formatting, signature normalization or calculation.
The imported conductor temperature is not checked against its field interval
before state application, and `CargaDTO` coerces booleans to integers. Load
quantity has no magnitude ceiling, and the partial unsafe signature marker can
collide for different Decimal values.

## Expected Result

External decimal inputs use one operational safety policy before calculation or
fixed serialization. Invalid imports remain atomic, canonical numeric strings
round-trip unchanged, the temperature interval is shared, and boolean load
quantities are rejected by the DTO itself. Load quantity uses one operational
ceiling across every input boundary, and unsafe signatures use a deterministic
digest plus explicit validity state.

## Scope

- Add a pure shared Decimal safety policy.
- Protect JSON decimal fields, DTO decimal inputs and Streamlit flow inputs.
- Share the inclusive temperature interval across JSON, domain and interface.
- Make fixed JSON serialization safe for every accepted input.
- Add focused and regression tests plus phase documentation.
- Bound declared load quantity without creating an electrical rule.
- Replace the partial unsafe marker with incremental SHA-256.
- Prevent invalid signatures from ever representing current results.

## Out of Scope

- Electrical calculations or normative limits.
- Global strict Pydantic configuration.
- Rejecting normal numeric strings.
- Dependency, lockfile, CI or deployment changes.
- Commit, push or merge without human approval.

## Risks

- Treating operational limits as electrical design rules.
- Breaking canonical Decimal strings or JSON round-trip.
- Restricting derived domain results with an external-input policy.
- Leaving an extreme zero exponent able to expand in fixed format.

## Required Approval

Human review of the complete diff and gate evidence is required before commit.
