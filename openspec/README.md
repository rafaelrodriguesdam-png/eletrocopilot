# OpenSpec Pilot

This directory contains a lightweight OpenSpec-style pilot for future
EletroCopilot changes.

No external OpenSpec CLI is installed in this phase. The structure is
documentary and intentionally small.

Only future changes should use this flow. As fases anteriores à Fase 21 não foram migradas.

Recommended flow:

1. Create a folder in `openspec/changes/<change-id>/`.
2. Copy the templates from `openspec/templates/`.
3. Fill proposal, specification, design and tasks.
4. Ask for human approval before implementation.
5. Implement one task at a time in a phase branch.
6. Review the real diff before commit.
