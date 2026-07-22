# Tasks - specify-versioning-and-reproducibility-contract

- [x] Confirmar branch e base
  - Files: Git metadata
  - Criterion: branch starts from synchronized clean main
  - Test: read-only Git inspection
  - Risk: mixing another phase
  - Completed when: branch and commit `0769ac4` are confirmed

- [x] Inventariar JSON atual
  - Files: JSON adapter, Pydantic models, Streamlit state and tests
  - Criterion: exporter format, importer compatibility, fields, types and versions are mapped
  - Test: source/test inspection and ephemeral Decimal experiment
  - Risk: describing a migration or schema artifact that does not exist
  - Completed when: phase table distinguishes current behavior and future identity

- [x] Inventariar regras e proveniência
  - Files: engineering, standards, Ledger, memorial and reports
  - Criterion: policy objects, embedded algorithms and metadata are classified
  - Test: source and reference inspection
  - Risk: treating code-distributed rules as an independent ruleset package
  - Completed when: current and partial provenance are explicit

- [x] Auditar cache
  - Files: repository-wide read-only search
  - Criterion: cache APIs, custom caches, global reuse and session state are covered
  - Test: documented search patterns
  - Risk: confusing session state with cache or persistence
  - Completed when: no-cache conclusion and future principles are recorded

- [x] Criar ADR 0009
  - Files: `docs/adrs/0009-politica-versionamento-proveniencia-reprodutibilidade.md`
  - Criterion: manifests, fingerprints, Decimal, JSON Schema, cache and Ledger are decided
  - Test: architectural review
  - Risk: presenting future behavior as implemented
  - Completed when: decisions, alternatives, consequences and limits are explicit

- [x] Documentar a Fase 23F e OpenSpec
  - Files: `docs/fase-23f.md` and this change
  - Criterion: inventory, matrix, risks and phased implementation are reviewable
  - Test: Markdown inspection
  - Risk: copying protected normative content
  - Completed when: the phase states that product behavior is unchanged

- [x] Atualizar descoberta documental
  - Files: ADR index, docs index, roadmap and MkDocs navigation
  - Criterion: ADR 0009 and Fase 23F are discoverable
  - Test: MkDocs strict build
  - Risk: unrelated documentation churn
  - Completed when: navigation resolves without warnings promoted to errors

- [x] Validar documentação e caminhos protegidos
  - Files: documentation diff only
  - Criterion: MkDocs and Git checks pass; protected diffs are empty
  - Test: requested command set and Git-flow verifier
  - Risk: hidden product or dependency change
  - Completed when: every check is recorded

- [ ] Obter revisão humana
  - Files: complete documentation diff
  - Criterion: human approves wording before commit
  - Test: explicit human review
  - Risk: agent self-approval
  - Completed when: responsible human authorizes the next Git action

## Future Implementation Tasks - Not Executed

- [ ] Fase 23G: create independent input, formula, expected-result, Ledger,
  reference and selected-boundary cases; do not validate absent fingerprints.
- [ ] Fase 23H: implement canonical ruleset payload, manifest and fingerprints,
  reusing Fase 23G cases.
- [ ] Fase 23I: generate/verify `project-1.0.schema.json`, importer compatibility
  and supported migrations.
- [ ] Fase 23J: implement “Revisar projeto” after its own approval.
- [ ] Fase 24A: implement power-supply system and available phases only after
  separate approval.
- [ ] Fase 24B: implement circuit connection and phase selection separately.
- [ ] Fase 24C: implement current according to connection type separately.
- [ ] Fase 24D: implement manual phase balancing separately.
- [ ] Fase 24E: implement deterministic balancing suggestion separately.

## Validation

- [x] MkDocs strict.
- [x] `git diff --check`.
- [x] `git diff --name-status` and `git diff --stat` reviewed.
- [x] Protected paths have no diff.
- [x] Git-flow verification passes.

## Dependencies

This documentary contract depends on ADRs 0004, 0005 and 0008, the numeric
safety policy from Fases 23C/23C.1, and the property evidence from Fase 23E.

## Stop Rule

Stop on any need to implement a manifest, hash, schema, migration, cache,
source/test/dependency change, normative content, commit, push, merge or deploy.
