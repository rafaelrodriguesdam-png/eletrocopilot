# Specification - document-mathematical-contract

## Current Behavior

Physical quantity Value Objects store Decimal values and unit metadata.
Engineering calculations manually combine their `.valor` fields. Decimal
arithmetic uses the unmodified default context, discrete calculations use
floor or ceiling where implemented, and reports use explicit display rounding.
JSON stores canonical decimal strings, CSV uses visual formatting, and charts
convert ready results to float. Ledger fields do not yet separate original,
calculation and presentation values.

## Expected Behavior

Documentation clearly separates the existing implementation from the approved
architectural contract and from pending implementation decisions. No runtime
behavior changes.

## Acceptance Criteria

- [x] Branch originates from the updated clean main.
- [x] All numeric Value Objects and canonical units are inventoried.
- [x] Decimal creation, context, arithmetic and conversions are mapped.
- [x] Existing floor, ceiling and presentation rounding are classified.
- [x] JSON, CSV, charts, formatting and Ledger numeric flows are documented.
- [x] ADR 0008 declares Decimal as the canonical domain numeric type.
- [x] ADR 0008 prohibits implicit unit conversion and incompatible operations.
- [x] Intermediate calculations remain free from visual rounding.
- [x] Normative rounding remains blocked without official or licensed source.
- [x] Future Ledger traceability fields are decided without claiming current
  implementation.
- [x] Float is restricted to adapters that require it.
- [x] The decision not to add Pint now is justified.
- [x] No new global Decimal precision is invented.
- [x] Current risks and pending decisions are explicit.
- [x] Product, tests, dependencies and generated artifacts remain unchanged.
- [x] MkDocs strict and Git checks pass.
- [ ] Human review approves the documentation before commit.

## States

- Numeric behavior distributed across code.
- Mathematical contract documented in the phase branch.
- Documentation validated.
- Human review approved.
- ADR integrated into main.

## Errors

Stop if the documentation would require changing runtime behavior, choosing a
new global precision, inventing normative rounding or adding a dependency.

## Compatibility

The change is documentation-only and preserves every calculation, serialized
format, visual output and public contract.

## Non-Functional Requirements

- Clear distinction between current behavior and future contract.
- No complete NBR 5410 compliance claim.
- No mathematical exactness claim for non-terminating Decimal divisions.
- Reviewable Markdown and strict MkDocs compatibility.
- No commit, push, merge or deploy without human approval.
