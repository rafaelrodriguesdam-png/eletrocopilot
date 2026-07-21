# Tasks - document-mathematical-contract

- [x] Confirmar branch e base
  - Files: Git metadata
  - Criterion: branch starts from updated clean main
  - Test: read-only Git inspection
  - Risk: mixing an unfinished phase
  - Completed when: main and origin/main have no divergence before branch creation

- [x] Mapear o fluxo numérico
  - Files: domain, application, engineering, standards, infrastructure and presentation
  - Criterion: Value Objects, Decimal, arithmetic, rounding, Ledger and adapters are covered
  - Test: source inspection and Decimal context query
  - Risk: overlooking an implicit float or rounding conversion
  - Completed when: the phase page contains the evidence map

- [x] Criar ADR 0008
  - Files: `docs/adrs/0008-politica-precisao-unidades-arredondamento.md`
  - Criterion: all ten required decisions and pending items are explicit
  - Test: human mathematical and architectural review
  - Risk: turning current defaults into unjustified final policy
  - Completed when: current, decided and pending behavior are separated

- [x] Documentar a fase e o OpenSpec
  - Files: `docs/fase-23d.md` and this OpenSpec change
  - Criterion: scope, evidence, risks, compatibility and reversal are reviewable
  - Test: Markdown inspection
  - Risk: claiming an implementation that did not occur
  - Completed when: documentation states that product behavior is unchanged

- [x] Atualizar descoberta documental
  - Files: ADR index, docs index, roadmap and MkDocs navigation
  - Criterion: ADR and phase can be found without unrelated navigation changes
  - Test: MkDocs strict
  - Risk: documentation drift
  - Completed when: links resolve in the documentation build

- [ ] Obter revisão humana
  - Files: complete documentation diff
  - Criterion: human approves wording before commit
  - Test: explicit human review
  - Risk: agent self-approval
  - Completed when: responsible human authorizes the next Git action

## Validation

- [x] MkDocs strict
- [x] `git diff --check`
- [x] `git status --short`
- [x] Protected paths have no diff
- [x] Git flow verification

## Dependencies

This phase depends on ADR 0002, ADR 0005, ADR 0007 and the numeric boundary
contract introduced by Fase 23C/23C.1.

## Stop Rule

Stop on any need to change source, tests, dependencies, calculation behavior,
normative policy, serialization, UI, reports, CI or deployment.
