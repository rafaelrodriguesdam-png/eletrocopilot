# AGENTS.md - EletroCopilot

This file is the permanent instruction source for Codex and compatible agents
working on EletroCopilot.

## Project Identity

- EletroCopilot is an academic MVP for preliminary residential electrical
  project support.
- The system is a technical copilot. It does not replace professional
  validation.
- Engineering calculations must be deterministic Python algorithms.
- AI must not perform engineering calculations.
- The project does not claim complete compliance with ABNT NBR 5410.

## Architecture

Main layers:

- `domain`: entities, value objects, enums and domain validation.
- `application`: DTOs, ports and use cases.
- `engineering`: deterministic engineering core and calculation ledger.
- `infrastructure`: reports, persistence adapters and future external
  adapters.
- `presentation/streamlit`: user interface and testable orchestration helpers.

Architectural invariants:

- domain nao importa Streamlit.
- presentation nao implementa regra eletrica.
- charts nao recalcula resultados.
- CSV nao recalcula resultados.
- renderizadores recebem resultados prontos.
- JSON persiste somente dados de entrada.
- resultados derivados nao entram no JSON.
- condutores continuam bloqueados sem dados oficiais suficientes.
- novos campos que afetem resultados entram na assinatura deterministica.
- todo novo campo relevante recebe teste de invalidacao.

## Tools

- Python 3.13.
- uv.
- Streamlit.
- pytest and Streamlit AppTest.
- Black.
- Ruff.
- MyPy.
- MkDocs.
- GitHub Actions.

Official commands:

```powershell
uv sync --frozen --group dev
uv run --frozen black .
uv run --frozen ruff check .
uv run --frozen mypy src tests
uv run --frozen pytest
uv run --frozen mkdocs build --strict
```

On the local Windows workspace it may be necessary to call:

```powershell
.\work\uv-runtime\Scripts\uv.exe
```

This local path must not become a project dependency.

## Git Flow

- Use one branch per phase.
- Keep `main` stable.
- Do not work directly on `main`.
- Do not use `push --force`.
- Do not use non-fast-forward merge in the normal flow.
- Use `scripts/git-flow.ps1`.
- Run verification before editing.
- Do not execute `finalizar` or `integrar` without explicit human approval.

Without explicit human approval for that specific action, agents must not run
any Git command that changes the working tree, index/staging, history,
references, branches, tags or remotes.

Examples of prohibited actions:

- `git add` or any staging action.
- commit.
- merge.
- rebase.
- checkout or switch.
- restore.
- reset.
- clean.
- stash.
- branch creation or removal.
- tag creation or removal.
- remote changes.
- push.
- deploy.
- `scripts/git-flow.ps1 finalizar`.
- `scripts/git-flow.ps1 integrar`.

Allowed read-only Git commands:

- `git status`.
- `git diff`.
- `git log`.
- `git show`.
- `git branch --show-current`.

## Normative Scope

- Do not claim complete NBR 5410 compliance.
- Do not copy private or licensed normative tables.
- Do not invent normative data.
- Do not select final conductors without validated data.
- Do not invent breakers, DR, DPS, conduits or materials.
- Document every blocking condition.

## Data and Security

- Use only fictitious data in tests and beta.
- Do not version secrets.
- Do not create `.streamlit/secrets.toml`.
- Do not expose personal data.
- Do not attack the remote environment.
- Offensive audits are allowed only on an authorized local or temporary copy.

## Implementation Workflow

Before editing:

- Read the approved specification.
- Review related files.
- Run existing focused tests when useful.
- Confirm branch and working tree.

During implementation:

- Change only required files.
- Do not expand scope.
- Do not perform opportunistic refactors.
- Stop if the change needs work outside the specification.
- Add regression tests.
- Do not weaken validations just to make tests pass.

After implementation:

- Run focused tests.
- Run Black, Ruff and MyPy.
- Run the full test suite.
- Run MkDocs strict.
- Run `git diff --check`.
- Report using the real diff as evidence.

## Human Approval Gate

Before commit, a human must review:

- approved specification;
- correct branch;
- real diff;
- requirement to test mapping;
- focused tests;
- full suite;
- quality tools;
- documentation;
- security notes when applicable;
- manual QA when applicable.

The agent does not approve its own work. Test success is evidence, not proof of
correctness.

## Stop Rule

Stop when:

- specification criteria are met;
- validations pass;
- a technical block needs human decision;
- an unplanned architectural change is required;
- a relevant security risk appears;
- the scope must be expanded.

Never continue indefinitely.
