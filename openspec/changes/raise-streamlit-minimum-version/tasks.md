# Tasks - raise-streamlit-minimum-version

- [x] Confirmar estado inicial
  - Files: Git metadata, `pyproject.toml`, `uv.lock`
  - Criterion: branch, base commit, clean tree and versions are recorded
  - Test: read-only Git and uv commands
  - Risk: changing the wrong branch
  - Completed when: branch `fase-22c2c-endurecer-streamlit` is confirmed

- [x] Executar baseline
  - Files: no tracked file changed
  - Criterion: all initial gates pass
  - Test: lock, Black, Ruff, MyPy, Pytest, coverage, MkDocs and diff check
  - Risk: hiding a pre-existing failure
  - Completed when: 595 tests and 93% coverage pass before the change

- [x] Elevar somente o requisito minimo
  - Files: `pyproject.toml`
  - Criterion: direct requirement is `streamlit>=1.54.0,<2.0`
  - Test: textual diff
  - Risk: changing the upper bound or another dependency
  - Completed when: only the Streamlit lower bound changes

- [x] Alinhar e comparar o lockfile
  - Files: `uv.lock`
  - Criterion: metadata matches the new requirement and versions do not change
  - Test: programmatic comparison against `HEAD:uv.lock`
  - Risk: unrelated package churn
  - Completed when: 85 entries remain and version changes are empty

- [x] Documentar a fase
  - Files: phase docs, navigation and OpenSpec
  - Criterion: scope, evidence, limitations and reversal are documented
  - Test: MkDocs strict build
  - Risk: claiming a security remediation
  - Completed when: documentation is discoverable and reviewable

- [x] Validar estado final
  - Files: no additional tracked files
  - Criterion: every post-change gate passes
  - Test: full requested command set
  - Risk: accepting metadata without compatibility evidence
  - Completed when: results match the baseline

- [ ] Obter revisao humana
  - Files: complete phase diff
  - Criterion: diff is approved before commit
  - Test: explicit human review
  - Risk: committing without approval
  - Completed when: responsible human approves the phase

## Validation

- [x] Frozen lock check passes.
- [x] Black passes without formatting files.
- [x] Ruff passes.
- [x] MyPy passes.
- [x] Full suite passes with 595 tests.
- [x] Coverage remains 93%.
- [x] MkDocs strict passes.
- [x] `git diff --check` passes.
- [x] Git-flow verification passes.
- [x] Source, tests and CI have no diff.

## Dependencies

This phase depends on the current Streamlit 1.59.0 lock resolution and the
existing 595-test baseline.

## Stop Rule

Stop on any package version change, gate failure, source/test/CI change, scope
expansion or request for commit, push, merge or deploy.
