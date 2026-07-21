# Tasks - pilot-property-based-testing

- [x] Confirmar estado inicial
  - Files: Git metadata and project governance
  - Criterion: branch, base commit and clean tree are recorded
  - Test: read-only Git commands
  - Risk: changing the wrong branch
  - Completed when: `fase-23e-piloto-hypothesis` at `0e9b3d4` is confirmed

- [x] Inspecionar contratos existentes
  - Files: numeric safety, Value Objects, loads, JSON, ledger and tests
  - Criterion: strategies reuse importable project constants
  - Test: design review
  - Risk: duplicating or inventing bounds
  - Completed when: inputs are mapped to existing contracts

- [x] Adicionar dependência de desenvolvimento
  - Files: `pyproject.toml`, `uv.lock`
  - Criterion: only Hypothesis and its required transitive package are added
  - Test: programmatic lock comparison
  - Risk: unrelated resolver churn
  - Completed when: existing package versions remain unchanged

- [x] Criar estratégias compartilhadas
  - Files: `tests/property_based/strategies.py`
  - Criterion: safe Decimal, quantity, physical inputs and small load lists exist
  - Test: focused property execution
  - Risk: slow or mostly invalid generation
  - Completed when: strategies generate valid real models within the policy

- [x] Implementar três propriedades
  - Files: `tests/property_based/test_numeric_properties.py`
  - Criterion: order, JSON and finite-flow contracts are checked
  - Test: 40, 40 and 20 examples respectively
  - Risk: testing a duplicated implementation
  - Completed when: all 100 examples pass through production capabilities

- [x] Documentar o piloto
  - Files: phase docs, navigation and OpenSpec
  - Criterion: scope, runtime, findings, risks and recommendation are explicit
  - Test: MkDocs strict build
  - Risk: presenting computational ranges as normative limits
  - Completed when: documentation is discoverable and reviewable

- [x] Validar estado final
  - Files: no additional tracked files
  - Criterion: all requested quality gates pass
  - Test: Black, Ruff, MyPy, full Pytest, MkDocs and Git checks
  - Risk: accepting the pilot with a regression
  - Completed when: every gate is recorded as passing

- [ ] Obter revisão humana
  - Files: complete phase diff
  - Criterion: diff is approved before commit
  - Test: explicit human review
  - Risk: committing without approval
  - Completed when: responsible human approves the phase

## Validation

- [x] Focused property tests pass with 100 generated examples.
- [x] Black check passes.
- [x] Ruff passes.
- [x] MyPy passes.
- [x] Full suite passes with 837 tests in 106.31 seconds.
- [x] MkDocs strict passes.
- [x] `git diff --check` passes.
- [x] Product source remains unchanged.
- [x] Existing dependency versions remain unchanged.

## Dependencies

This pilot depends on the numeric safety policy from Fases 23C and 23C.1 and the
mathematical contract documented by ADR 0008.

## Stop Rule

Stop on source changes, unrelated dependency changes, new engineering rules,
uncontrolled performance cost or any request for commit, push, merge or deploy.
