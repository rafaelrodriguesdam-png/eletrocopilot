# Tasks

- [x] Criar especificacao OpenSpec da fase
  - Files: `openspec/changes/safe-unexpected-error-presentation/*.md`
  - Criterion: APPSEC-004, escopo, operacoes e limites estao documentados
  - Test: revisao humana
  - Risk: ampliar para auditoria de dependencias ou monitoramento remoto
  - Completed when: proposal, design, specification e tasks existem

- [x] Criar politica central de erros inesperados
  - Files: `src/eletrocopilot/presentation/error_handling.py`
  - Criterion: mensagens seguras e operation IDs estaveis
  - Test: teste unitario de log formatado completo sem dados da excecao
  - Risk: tornar validacoes esperadas genericas
  - Completed when: politica nao importa Streamlit, nao usa `logger.exception`,
    nao usa `exc_info` e nao registra dados do usuario

- [x] Proteger fronteiras Streamlit
  - Files: `src/eletrocopilot/presentation/streamlit/app.py`
  - Criterion: geracao, JSON, CSV e Markdown usam mensagens seguras
  - Test: AppTest com excecoes sentinela
  - Risk: downloads parciais ou estado parcialmente atualizado
  - Completed when: excecoes inesperadas nao vazam detalhes na UI

- [x] Preservar validacoes especificas
  - Files: `tests/unit/presentation/test_streamlit_safe_unexpected_errors.py`
  - Criterion: JSON acima de limite continua exibindo mensagem especifica
  - Test: AppTest de erro esperado
  - Risk: esconder erro de entrada do usuario
  - Completed when: `StreamlitInputValidationError` segue fora da politica

- [x] Corrigir logging apos revisao humana
  - Files: `src/eletrocopilot/presentation/error_handling.py`,
    `tests/unit/presentation/test_streamlit_safe_unexpected_errors.py`
  - Criterion: log contem somente operation ID e `details_suppressed=true`
  - Test: `StreamHandler` com `StringIO` e formatter real
  - Risk: `logger.exception` vazar traceback e `str(exc)`
  - Completed when: log formatado nao contem token, caminho, tipo de excecao,
    traceback ou mensagem original

- [x] Documentar a fase
  - Files: `docs/fase-22b4.md`, `docs/roadmap.md`, `mkdocs.yml`
  - Criterion: mitigacao e limites descritos sem declarar nova funcionalidade
  - Test: `mkdocs build --strict`
  - Risk: afirmar cobertura fora da interface Streamlit atual
  - Completed when: documentacao compila

- [x] Registrar validacao remota da APPSEC-004
  - Files: `docs/fase-22b4.md`, `docs/roadmap.md`,
    `openspec/changes/safe-unexpected-error-presentation/tasks.md`,
    `openspec/changes/safe-unexpected-error-presentation/specification.md`
  - Criterion: evidencia remota registra data, ambiente, operacao,
    resultado visual, resultado de logs e exclusao do laboratorio temporario
  - Test: validacao em 15/07/2026 no Streamlit Community Cloud com operacao
    `generate_results` e excecao sentinela ficticia
  - Risk: afirmar que o sistema inteiro esta livre de falhas de seguranca
  - Completed when: APPSEC-004 fica marcada como totalmente mitigada somente
    para as fronteiras de apresentacao protegidas e para a politica central de
    logging validada

## Validation

- [x] Focused tests:
- [x] Black:
- [x] Ruff:
- [x] MyPy:
- [x] Full test suite:
- [x] Coverage:
- [x] MkDocs:
- [x] `git diff --check`:
- [x] Remote validation of APPSEC-004:

## Dependencies

A fase depende da auditoria APPSEC-004 e dos fluxos Streamlit existentes.

## Stop Rule

Parar se for necessario alterar motor de engenharia, calculos, regras
normativas, JSON schema, CSV schema, PDF, IA, banco, login, deploy ou qualquer
Git de escrita.
