# Design

## Affected Files

- File: `src/eletrocopilot/presentation/streamlit/json_local.py`
- File: `src/eletrocopilot/presentation/streamlit/app.py`
- File: `tests/unit/presentation/test_streamlit_json_local.py`
- File: `docs/fase-22b2.md`

## Flow

1. A interface recebe o `UploadedFile`.
2. Se `UploadedFile.size` estiver disponivel, o tamanho declarado e validado
   antes de `getvalue()`.
3. O payload real em bytes e validado antes de decode, `json.loads` e Pydantic.
4. O JSON e decodificado como UTF-8 e parseado pelo parser padrao.
5. `JSONDecodeError`, `RecursionError` e `ValueError` do parser sao convertidos
   em erros controlados.
6. A profundidade e calculada sobre o objeto ja desserializado.
7. O modelo Pydantic aplica limites de texto, listas e total de cargas.
8. A conversao de erros Pydantic limita a exibicao aos primeiros 20 itens e
   acrescenta uma issue resumida quando houver mais erros.
9. Somente apos todas as validacoes o projeto e convertido para entrada da
   interface e aplicado ao `session_state`.

## Data and States

Os limites nao sao persistidos no JSON. A importacao continua salvando apenas
dados de entrada com `schema_version` `1.0`. Importacoes rejeitadas nao limpam
projeto, resultados, assinatura ou dados existentes.

## Architecture

A regra fica em `json_local.py`, que ja e o porteiro da importacao/exportacao
local. A camada Streamlit nao interpreta estrutura JSON e nao implementa regra de
engenharia. O motor de engenharia permanece inalterado.

Os tres campos visuais de texto da interface usam a constante
`MAX_JSON_TEXT_LENGTH`, mantendo o contrato de entrada coerente entre digitacao e
importacao JSON.

## Alternatives Considered

- Alternative: criar parser customizado para profundidade antes de `json.loads`.
  - Rejeitada por aumentar superficie de erro e escopo.
- Alternative: aplicar apenas limite do `file_uploader`.
  - Rejeitada porque o limite precisa proteger tambem chamadas puras/testaveis e
    payloads programaticos.
- Alternative: aumentar `schema_version`.
  - Rejeitada porque a estrutura de dados continua a mesma.

## Risks

- Risk: arquivos manuais grandes podem ser rejeitados.
  - Mitigacao: documentar limites operacionais da beta.
- Risk: `json.loads` pode levantar `RecursionError` em payload profundamente
  aninhado antes da validacao de profundidade.
  - Mitigacao: converter essa excecao em erro controlado.
- Risk: `json.loads` pode levantar `ValueError` para literal numerico muito
  grande antes da validacao Pydantic.
  - Mitigacao: converter essa excecao em erro controlado sem expor detalhes
    internos.
- Risk: muitos erros Pydantic podem gerar excesso de avisos na UI.
  - Mitigacao: limitar a exibicao e acrescentar uma issue resumida.

## Reversal Plan

Reverter os limites em `json_local.py`, remover a checagem preliminar de
`app.py`, remover os testes novos e retirar a documentacao da fase. Como o
schema do arquivo nao muda, nao ha migracao de dados.
