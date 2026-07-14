# Tasks

- [x] Criar especificacao OpenSpec da fase
  - Files: `openspec/changes/csv-formula-neutralization/*.md`
  - Criterion: problema, escopo e politica estao documentados.
  - Test: revisao humana.
  - Risk: escopo misturar outros achados AppSec.
  - Completed when: documentos existem e limitam a fase a APPSEC-001.

- [x] Implementar neutralizacao central
  - Files: `src/eletrocopilot/presentation/streamlit/csv_export.py`
  - Criterion: `_write_csv` aplica `_neutralize_csv_cell` a todas as celulas.
  - Test: testes unitarios da funcao central.
  - Risk: converter valores numericos para string antes do `csv.writer`.
  - Completed when: strings perigosas recebem apostrofo e demais valores sao
    preservados.

- [x] Cobrir exportacoes reais
  - Files: `tests/unit/presentation/test_streamlit_csv_export.py`
  - Criterion: quadro de cargas, circuitos e materiais preliminares protegem
    campos influenciados pelo usuario.
  - Test: pytest focado de CSV.
  - Risk: testar apenas helper privado e perder comportamento publico.
  - Completed when: exportadores publicos sao exercitados.

- [x] Documentar a fase
  - Files: `docs/fase-22b1.md`, `docs/roadmap.md`, `mkdocs.yml`
  - Criterion: origem, politica, caracteres, testes e limitacoes estao claros.
  - Test: `mkdocs build --strict`.
  - Risk: marcar outros achados AppSec como resolvidos.
  - Completed when: documentacao compila e APPSEC-002/003/004 continuam
    pendentes.

## Validation

- [x] Focused tests:
- [x] Black:
- [x] Ruff:
- [x] MyPy:
- [x] Full test suite:
- [x] MkDocs:
- [x] `git diff --check`:

## Dependencies

A implementacao depende da auditoria AppSec APPSEC-001 e nao depende de nova
biblioteca.

## Stop Rule

Stop on scope expansion, security risk, failing requirement or need for human
decision.
