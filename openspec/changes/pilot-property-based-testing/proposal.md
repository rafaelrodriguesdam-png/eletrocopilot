# Proposal - pilot-property-based-testing

## Problem

The existing example-based suite has strong explicit coverage, but it exercises
only the inputs selected manually. The project needs evidence on whether a
small property-based layer can explore safe combinations without duplicating
the engineering engine or making CI excessively slow.

## Motivation

Use Hypothesis in a controlled pilot to validate three existing contracts:
specific-load order invariance, canonical JSON round-trip and finite outputs for
accepted numeric inputs.

## Expected Result

Hypothesis is a development-only dependency. Reusable strategies derive their
bounds from the project's numeric safety policy, 100 moderate examples exercise
the three selected properties, and all existing tests remain unchanged and
passing.

## Scope

- Add Hypothesis only to the development dependency group.
- Add small reusable strategies under `tests/property_based/`.
- Add exactly three initial property tests.
- Document runtime, findings, limitations and expansion decision.
- Update documentation discovery and MkDocs navigation.

## Out of Scope

- Source code, schema, Streamlit, calculation or report changes.
- Electrical or normative bounds and new engineering rules.
- Pint, global Hypothesis profiles or replacement of traditional tests.
- General dependency upgrades.
- Commit, push, merge or deploy.

## Risks

- Generating inputs outside the real safety policy.
- Duplicating production calculations in assertions.
- Comparing timestamps or incidental ordering as technical behavior.
- Slowing CI with oversized lists or excessive examples.
- Treating generated examples as substitutes for explicit normative tests.

## Required Approval

Human review is required before commit. Stop if a property requires production
changes, new engineering rules or unrelated dependency updates.
