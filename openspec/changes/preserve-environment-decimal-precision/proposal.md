# Proposal — EC-03

## Problem
The audit reproduced a silent input change: editing and saving a kitchen with perimeter Decimal('7.0000000000000001') writes Decimal('7.0'), changing the calculated minimum outlet count from 3 to 2. The input is valid, even though its precision exceeds realistic residential measurements.

## Scope and Approval
The user requested continuation of the audit corrections on 2026-10-28 after EC-01 and EC-02 integration. This local change implements the audit's concrete EC-03 recommendation: preserve original measurements when the numeric controls have not changed. Source base: main adc4942609d6f62d083d3bc8e0aadb2101be7871. Prepared in an isolated, hash-verified source snapshot without Git mutations. Proposed branch: fix/preserve-environment-decimal-precision.

Review of the real diff and specific approval remain required before branch creation, commit or publication. Integration/deployment are separate gates.

## Out of Scope
Engineering formulas, schemas, dependency versions, arbitrary-precision textual input, and precision policy for other editors (loads, voltages and conductor criteria).
