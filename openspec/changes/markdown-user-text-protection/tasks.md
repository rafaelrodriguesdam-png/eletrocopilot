# Tasks

- [x] Criar especificacao OpenSpec da fase
  - Files: `openspec/changes/markdown-user-text-protection/*.md`
  - Criterion: APPSEC-003, escopo, politica e limites estao documentados.
  - Test: revisao humana.
  - Risk: marcar XSS como confirmado ou misturar APPSEC-004.
  - Completed when: documentos existem e limitam a fase a Markdown.

- [x] Implementar politica central
  - Files: `src/eletrocopilot/infrastructure/reports/formatting.py`
  - Criterion: texto inline e tabela reutilizam a mesma politica, incluindo
    neutralizacao de autolinks residuais.
  - Test: testes unitarios com saida esperada completa.
  - Risk: escape duplo ou quebra de texto seguro.
  - Completed when: sintaxe Markdown/HTML de usuario vira texto literal.

- [x] Proteger renderizadores reais
  - Files: `src/eletrocopilot/infrastructure/reports/*.py`
  - Criterion: memorial, levantamento e consolidado protegem valores de usuario.
  - Test: regressao de renderizacao com entradas Markdown, URLs, `www.` e
    e-mails controlados.
  - Risk: escapar estrutura interna do documento.
  - Completed when: estrutura do relatorio permanece e valores maliciosos sao
    literais.

- [x] Cobrir valor entregue ao Streamlit
  - Files: `tests/unit/presentation/test_streamlit_markdown_protection.py`
  - Criterion: `st.markdown` recebe texto sem tokens continuos de autolink.
  - Test: AppTest minimo sem navegador real.
  - Risk: validar apenas helper e esquecer a camada que chama o renderer.
  - Completed when: o valor inspecionado em AppTest contem escapes de pontuacao.

- [x] Documentar a fase
  - Files: `docs/fase-22b3.md`, `docs/roadmap.md`, `mkdocs.yml`
  - Criterion: APPSEC-003 ampliado contra autolinks residuais e APPSEC-004
    pendente.
  - Test: `mkdocs build --strict`.
  - Risk: documentar conformidade excessiva.
  - Completed when: documentacao compila e limita a correcao a Markdown.

## Validation

- [x] Focused tests:
- [x] Black:
- [x] Ruff:
- [x] MyPy:
- [x] Full test suite:
- [x] Coverage:
- [x] MkDocs:
- [x] `git diff --check`:

## Dependencies

A implementacao depende da auditoria AppSec APPSEC-003 e nao depende de nova
biblioteca.

## Stop Rule

Stop on scope expansion, security risk, failing requirement or need for human
decision.
