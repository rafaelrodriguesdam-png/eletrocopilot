# Tasks

- [x] Criar OpenSpec da mitigacao APPSEC-002
  - Files: `openspec/changes/json-import-safety-limits/`
  - Criterion: limites documentados como operacionais da beta
  - Test: revisao documental
  - Risk: confundir limites de seguranca com regra normativa
  - Completed when: proposal, specification, design e tasks existem

- [x] Centralizar limites em `json_local.py`
  - Files: `src/eletrocopilot/presentation/streamlit/json_local.py`
  - Criterion: constantes aprovadas sem magic numbers espalhados
  - Test: testes unitarios de borda
  - Risk: bloquear JSON valido exportado pelo proprio sistema
  - Completed when: round-trip existente continua passando

- [x] Validar tamanho antes de decode e parse
  - Files: `src/eletrocopilot/presentation/streamlit/json_local.py`,
    `src/eletrocopilot/presentation/streamlit/app.py`
  - Criterion: `1_048_577` bytes rejeitado antes de `json.loads`
  - Test: monkeypatch de `json.loads`
  - Risk: leitura desnecessaria do corpo no Streamlit
  - Completed when: `UploadedFile.size` e tamanho real sao verificados

- [x] Validar cardinalidade, texto e profundidade
  - Files: `src/eletrocopilot/presentation/streamlit/json_local.py`
  - Criterion: limites de ambientes, cargas, texto e profundidade aplicados
  - Test: testes de exatamente limite e limite + 1
  - Risk: mensagem Pydantic muito tecnica
  - Completed when: mensagens amigaveis cobrem cada limite

- [x] Atualizar testes e documentacao
  - Files: `tests/unit/presentation/test_streamlit_json_local.py`,
    `docs/fase-22b2.md`, `docs/roadmap.md`, `mkdocs.yml`
  - Criterion: APPSEC-002 mitigado sem tocar APPSEC-003/004
  - Test: suite completa
  - Risk: ampliar escopo
  - Completed when: validacoes locais passam

- [x] Aplicar microcorrecao da revisao humana
  - Files: `src/eletrocopilot/presentation/streamlit/json_local.py`,
    `src/eletrocopilot/presentation/streamlit/app.py`,
    `tests/unit/presentation/test_streamlit_json_local.py`,
    `docs/fase-22b2.md`
  - Criterion: `ValueError` do parser controlado, textos visuais limitados e
    exibicao de erros Pydantic limitada
  - Test: testes focados de JSON e AppTest de atomicidade
  - Risk: ampliar escopo para APPSEC-003/004
  - Completed when: validacoes locais passam sem tocar audit report, CSV,
    dependencias, CI ou motor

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

Os testes dependem da implementacao dos limites e da checagem preliminar de
upload. A documentacao depende da decisao final de mensagens e escopo.

## Stop Rule

Parar se for necessario alterar motor de engenharia, schema version, CSV,
Markdown, dependencias, infraestrutura, autenticacao, banco, PDF, IA, deploy ou
qualquer regra normativa/eletrica.
