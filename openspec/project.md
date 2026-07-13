# EletroCopilot Project Context

## Objective

EletroCopilot is an academic MVP that supports preliminary organization of
residential electrical project data.

## Users

- Electrical technicians and engineering students.
- Professors and reviewers evaluating the academic MVP.
- Future private beta testers using fictitious data.

## Architecture

- Domain models hold entities, value objects and enums.
- Application use cases receive DTOs and create domain objects.
- Engineering modules perform deterministic calculations and write ledgers.
- Infrastructure renders reports and exports derived artifacts.
- Streamlit presentation orchestrates input, state and display.

## Stack

Python 3.13, uv, Streamlit, Pydantic, pytest, AppTest, Black, Ruff, MyPy,
MkDocs and GitHub Actions.

## Limitations

- No PDF generation in the product.
- No AI feature in the product.
- No database, login or SaaS layer.
- No final conductors, breakers, voltage drop, DR, DPS or conduits.
- No complete NBR 5410 implementation.

## Commands

```powershell
uv sync --frozen --group dev
uv run --frozen black .
uv run --frozen ruff check .
uv run --frozen mypy src tests
uv run --frozen pytest
uv run --frozen mkdocs build --strict
```

## Conventions

- Keep changes small and phase-based.
- Prefer deterministic code and explicit tests.
- Keep presentation separate from engineering rules.
- Treat coverage as information, not approval.

## Normative Policy

Do not copy private/licensed normative tables. Do not invent normative values.
Document assumptions and blocks.

## Test Policy

Every behavior change needs focused tests. Interface regressions should use
Streamlit AppTest when feasible.

## Git Flow

Use one branch per phase and do not integrate without human approval.

## Definition of Done

- Requirements implemented or explicitly blocked.
- Focused tests and full suite pass.
- Black, Ruff, MyPy and MkDocs pass.
- Diff reviewed.
- Human approval obtained before commit.
