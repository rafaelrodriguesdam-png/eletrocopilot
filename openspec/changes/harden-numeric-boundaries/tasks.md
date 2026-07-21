# Tasks - harden-numeric-boundaries

- [x] Confirmar estado inicial
  - Files: Git metadata and governance documents
  - Criterion: branch, commit and clean tree are recorded
  - Test: read-only Git commands

- [x] Criar politica decimal compartilhada
  - Files: `domain/numeric_safety.py`
  - Criterion: failures are classified before risky formatting
  - Test: `test_numeric_safety.py`

- [x] Endurecer fronteiras externas
  - Files: DTO, JSON, Streamlit flow and temperature criteria
  - Criterion: audited extreme values are rejected with controlled paths
  - Test: focused DTO, JSON, flow and domain tests

- [x] Preservar compatibilidade
  - Files: JSON adapter and signature
  - Criterion: numeric strings, enums, round-trip and atomic import remain valid
  - Test: JSON and AppTest regressions

- [x] Documentar a fase
  - Files: phase docs, roadmap, index, navigation and OpenSpec
  - Criterion: operational limits and non-normative meaning are explicit
  - Test: MkDocs strict build

- [x] Executar validacao completa
  - Files: no additional production scope
  - Criterion: every requested quality gate passes
  - Test: Black, Ruff, MyPy, Pytest, MkDocs and Git checks
  - Completed when: 834 tests and every requested gate pass

- [x] Limitar quantidade declarada
  - Files: numeric policy, JSON, DTO, entity, flow and widget
  - Criterion: inclusive maximum is enforced before state or calculation
  - Test: boundary matrices and atomic AppTest import

- [x] Endurecer assinatura insegura
  - Files: Streamlit flow signature
  - Criterion: distinct unsafe values have distinct digests and are never fresh
  - Test: collision regression and explicit invalid-state tests

- [x] Validar o maior valor permitido ponta a ponta
  - Files: integration regression
  - Criterion: reports, CSV and charts complete without numeric exceptions
  - Test: `test_numeric_boundary_flow.py`

- [ ] Obter revisao humana
  - Files: complete phase diff
  - Criterion: approval occurs before commit
  - Test: explicit human review

## Stop Rule

Stop on dependency changes, engineering or normative scope expansion, failed
quality gates, or a request to commit, push or merge without human approval.
