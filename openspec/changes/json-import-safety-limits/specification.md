# Specification

## Current Behavior

A importacao JSON valida schema, tipos e valores basicos, mas nao possui limites
explicitos para tamanho de arquivo, numero de ambientes, cargas persistidas,
comprimento de textos ou profundidade estrutural.

## Expected Behavior

O importador deve rejeitar arquivos acima de `1_048_576` bytes, estruturas com
mais de `100` ambientes, mais de `100` cargas especificas/TUE por ambiente, mais
de `500` cargas especificas/TUE no total, textos com mais de `120` caracteres e
profundidade JSON maior que `20`.

A interface deve aplicar o mesmo limite de `120` caracteres nos campos visuais de
nome do projeto, nome do ambiente e nome da carga. Quando a validacao Pydantic
produzir muitos erros, somente os primeiros `20` devem ser apresentados, com uma
issue resumida ao final.

Esses limites sao operacionais da beta: protegem memoria, CPU e experiencia do
usuario. Eles nao sao limites eletricos, nao sao regra normativa e nao representam
conformidade completa com a ABNT NBR 5410.

## Acceptance Criteria

- [ ] O tamanho informado pelo upload e verificado antes de ler o corpo quando
  disponivel.
- [ ] O tamanho real em bytes e verificado antes de decode, `json.loads` ou
  validacao Pydantic.
- [ ] Payload com exatamente `1_048_576` bytes nao e rejeitado pelo limite.
- [ ] Payload com `1_048_577` bytes e rejeitado antes de `json.loads`.
- [ ] JSON valido exportado pelo sistema continua importavel.
- [ ] Importacao invalida ou acima do limite nao altera `session_state`.
- [ ] Mensagens de erro sao controladas e nao exibem traceback, caminho local ou
  payload bruto.
- [ ] `ValueError` produzido por `json.loads` vira erro controlado para valor
  numerico excessivamente grande ou invalido.
- [ ] Campos visuais de projeto, ambiente e carga usam `MAX_JSON_TEXT_LENGTH`.
- [ ] Erros Pydantic acima do limite exibem somente os primeiros itens e uma
  issue resumida.
- [ ] O schema version permanece `1.0`.

## States

- Sem arquivo: interface permanece inalterada.
- Arquivo valido: entrada validada e aplicada de forma atomica.
- Arquivo invalido: estado atual preservado.
- Arquivo acima de limite: estado atual preservado e mensagem amigavel exibida.

## Errors

- Arquivo maior que 1 MiB.
- JSON malformado.
- UTF-8 invalido.
- Valor numerico excessivamente grande ou invalido no parser JSON.
- Recursao excessiva no parser ou na validacao de profundidade.
- Profundidade acima de 20.
- Mais de 100 ambientes.
- Mais de 100 cargas especificas/TUE por ambiente.
- Mais de 500 cargas especificas/TUE no total.
- Texto acima de 120 caracteres.
- Campos extras ou valores invalidos.
- Outros erros de validacao nao exibidos por limite operacional de mensagens.

## Compatibility

O formato exportado pelo EletroCopilot deve continuar importavel. A fase nao
cria `schema_version` novo, nao salva resultados e nao altera motor, calculos,
CSV, graficos, Markdown ou relatorios.

## Non-Functional Requirements

Os limites devem ficar centralizados no modulo JSON local, com testes de borda e
sem dependencias novas. A interface Streamlit deve apenas coletar o arquivo,
executar a checagem preliminar e delegar a validacao ao contrato JSON.
