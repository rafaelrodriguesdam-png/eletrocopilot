# Tasks - remediate-black-development-vulnerabilities

- [x] Confirmar estado inicial
  - Files: Git metadata, `pyproject.toml`, `uv.lock`
  - Criterion: branch, status, tool versions and dependency versions recorded
  - Test: read-only commands
  - Risk: updating on wrong branch
  - Completed when: branch `fase-22c2a1-atualizar-black` was confirmed

- [x] Executar baseline
  - Files: no product files changed
  - Criterion: Black check, Ruff, MyPy, Pytest, coverage and MkDocs pass before
    update
  - Test: baseline logs under `work/security-audit/fase-22c2a1/`
  - Risk: hiding pre-existing failure
  - Completed when: all baseline commands exited 0

- [x] Atualizar somente Black
  - Files: `pyproject.toml`, `uv.lock`
  - Criterion: Black pinned and locked to `26.3.1`
  - Test: package diff before/after
  - Risk: unrelated dependency churn
  - Completed when: only Black version changed

- [x] Sincronizar ambiente
  - Files: local environment only
  - Criterion: sync uses frozen lockfile
  - Test: `uv sync --frozen --group dev`
  - Risk: unintended resolution
  - Completed when: Black installed as 26.3.1 and Pytest remains 8.4.2

- [x] Validar apos upgrade
  - Files: no source or test changes
  - Criterion: official quality gates pass
  - Test: post-update logs under `work/security-audit/fase-22c2a1/`
  - Risk: Black requiring formatting
  - Completed when: Black check, Ruff, MyPy, Pytest, coverage and MkDocs pass

- [x] Auditar dependencias novamente
  - Files: `work/security-audit/fase-22c2a1/*`
  - Criterion: production/full scans with PyPI and OSV are recorded
  - Test: parse pip-audit JSON outputs
  - Risk: declaring remediation without scanner evidence
  - Completed when: Black findings are absent and Pytest remains open

- [x] Documentar fase
  - Files: `docs/fase-22c2a1.md`, `docs/index.md`, `docs/roadmap.md`,
    `mkdocs.yml`, OpenSpec files
  - Criterion: scope, commands, results and remaining findings documented
  - Test: `mkdocs build --strict`
  - Risk: overstating security result
  - Completed when: docs compile and state limits clearly

## Validation

- [x] Focused tests: dependency diff and pip-audit parsing.
- [x] Black check: passed.
- [x] Ruff: passed.
- [x] MyPy: passed.
- [x] Full test suite: passed, 595 tests.
- [x] Coverage: passed, 93%.
- [x] MkDocs: passed.
- [x] `git diff --check`: passed.
- [x] `scripts/git-flow.ps1 verificar`: passed.

## Dependencies

This phase depends on the Fase 22C.1 dependency audit and treats only `DEP-001`.

## Stop Rule

Stop if Pytest must be updated, unrelated dependencies change, Black requires
formatting, source/test files must change, Git write action is needed or deploy
is requested.
