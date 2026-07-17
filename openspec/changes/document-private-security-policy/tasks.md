# Tasks - document-private-security-policy

- [x] Confirmar contexto e escopo
  - Files: existing governance, security, beta and audit documentation
  - Criterion: academic/private constraints and `OPS-GH-001` are identified
  - Test: read-only review of repository documentation
  - Risk: contradicting existing governance
  - Completed when: policy decisions are approved by the responsible human

- [x] Criar política de segurança
  - Files: `SECURITY.md`
  - Criterion: reporting, supported versions, safe evidence, testing limits,
    internal handling and limitations are documented
  - Test: human content review and Markdown inspection
  - Risk: inventing contact, deadline or legal guarantee
  - Completed when: all approved policy requirements are represented

- [x] Documentar a fase
  - Files: `docs/fase-22c2b.md`
  - Criterion: objective, context, decisions, scope, status and limitations are
    documented
  - Test: `mkdocs build --strict`
  - Risk: describing a documentary action as a technical security correction
  - Completed when: `OPS-GH-001` is documented-addressed pending integration

- [x] Registrar contrato OpenSpec
  - Files: proposal, specification, design and tasks for this change
  - Criterion: scope, acceptance criteria, risks, reversal and stop rules exist
  - Test: document review
  - Risk: missing the human approval gate
  - Completed when: the change is independently reviewable

- [x] Atualizar descoberta documental
  - Files: `docs/index.md`, `docs/roadmap.md`, `mkdocs.yml`
  - Criterion: phase is discoverable without exposing the root policy as a
    duplicate technical page
  - Test: MkDocs strict build
  - Risk: changing unrelated navigation
  - Completed when: only the phase navigation and history are added

- [x] Obter revisão humana
  - Files: all phase documentation
  - Criterion: content and evidence are approved before commit or integration
  - Test: explicit human review
  - Risk: making the policy official without owner approval
  - Completed when: the responsible human approved the content before commit;
    integration into `main` remains a later step

## Validation

- [x] Black check passes without formatting files.
- [x] Ruff passes.
- [x] MyPy passes.
- [x] Full test suite passes.
- [x] MkDocs strict passes.
- [x] `git diff --check` passes.
- [x] Protected paths have no diff.

## Dependencies

This phase depends on the Fase 22C.1 finding `OPS-GH-001` and on the approved
security, beta and AI governance already present in the repository.

## Stop Rule

Stop if implementation requires any product, test, dependency, CI, GitHub
configuration or deployment change, or if a contact method, deadline or legal
commitment would need to be invented.
