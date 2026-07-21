# Proposal - document-mathematical-contract

## Problem

The project uses Decimal-based physical quantities, explicit discrete
rounding in some algorithms, display rounding, float-only adapters and a
Calculation Ledger, but the mathematical contract is distributed across code.
Without one decision record, future phases may mix calculation precision,
presentation formatting and normative rounding.

## Motivation

Documenting the current behavior before adding more electrical algorithms
reduces ambiguity and creates a review gate for precision, units and rounding.
The decision must remain honest about current gaps and must not alter product
behavior.

## Expected Result

ADR 0008 records Decimal as the canonical domain type, canonical units,
dimensional compatibility, calculation-versus-presentation rounding, Ledger
traceability expectations, float adapter boundaries and the decision not to
add Pint now. Current behavior and pending decisions are documented separately.

## Scope

- Inspect current numeric flows and conversions.
- Create ADR 0008 and the Fase 23D record.
- Add a dedicated OpenSpec change.
- Update ADR index, documentation discovery, roadmap and MkDocs navigation.

## Out of Scope

- Source code or test changes.
- New Decimal context or precision.
- Calculation, unit conversion or rounding behavior changes.
- Normative rounding rules.
- Ledger schema implementation.
- Pint, Hypothesis or any dependency change.
- JSON, CSV, Streamlit, charts or generated report changes.

## Risks

- Describing the default Decimal context as an intentional final policy.
- Calling a context-rounded non-terminating division mathematically exact.
- Presenting display rounding as a normative rule.
- Claiming the current Ledger already stores fields planned for the future.
- Claiming Value Objects provide automatic dimensional algebra.

## Required Approval

Human review of the inventory, ADR wording and complete documentation diff is
required before commit, push or integration.
