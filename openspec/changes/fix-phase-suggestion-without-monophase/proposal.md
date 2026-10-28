# Proposal — EC-01

## Problem
A valid partial connection plan containing only a two-phase circuit displays calculated currents, then crashes while requesting a monophase balance suggestion. The connection editor becomes inaccessible.

## Scope
Isolate optional suggestions from valid current results in overview and circuits. Preserve inputs, manual connections, calculated metrics and editing. Handle expected unavailability and suppress unexpected exception details.

## Out of Scope
Engineering formulas, JSON schemas, current calculation, automatic connections, dependency updates and unrelated audit findings.

## Required Approval
The user approved implementation on 2026-10-28 ("Ok, faça") following the comprehensive audit and EC-01 recommendation. This records implementation approval only. Branch creation, commit, publication and integration remain subject to the specific AGENTS.md gates.

Base: main 34dd8ff2f6a7ad9707e1e42ac625dc8b5cac1999. Prepared in an isolated source snapshot without changing Git references. Proposed branch: fix/phase-suggestion-without-monophase.
