# Fase 23G - Casos de referência independentes

## Objetivo

Criar uma bancada pequena, versionada e legível de resultados derivados sem
usar o motor para descobrir o valor esperado. Cada caso registra entradas,
fórmula, conta independente, resultado fixo, origem dos parâmetros, referências
do repositório e expectativas estáveis do Calculation Ledger.

As oito derivações foram revisadas internamente e os casos estão em
`human_reviewed`. Independência e revisão interna não significam certificação,
validação normativa oficial ou conformidade completa com a ABNT NBR 5410. O
estado `approved_as_project_reference_case` é distinto e não é usado nesta
fase.

## Escopo preservado

A fase adiciona somente fixtures, testes e documentação. Não altera `src/`,
dependências, políticas normativas, JSON de produção, Ledger de produção,
Streamlit ou cálculos. Também não implementa manifesto, fingerprint, hash,
schema público, migração, alimentação ou balanceamento de fases.

## Critérios de seleção

Um caso foi selecionado quando:

- a capacidade já existia no motor determinístico;
- fórmula, parâmetros e referência podiam ser confirmados no repositório;
- o resultado podia ser calculado manualmente antes de executar o motor;
- a comparação podia usar `Decimal`, sem passagem por `float`;
- o Ledger possuía campos estáveis úteis para regressão;
- o caso acrescentava uma capacidade ou fronteira sem repetir toda a suíte.

Foram escolhidos oito casos. Isso mantém a bancada rápida e revisável.

## Capacidades examinadas

| Capacidade | Motor e saída | Política ou fórmula | Decisão |
| --- | --- | --- | --- |
| Potência unitária de TUE | `specific_loads/residential.py`; `PotenciaVA` e Ledger | `P_total = P_unitaria * quantidade` | Selecionada. |
| Agregação de cargas | `specific_loads/residential.py`; potência total | Soma das potências totais declaradas | Selecionada. |
| Iluminação | `lighting/residential.py`; potência e Ledger | Parâmetros de `LIGHTING_MINIMUM_POWER_POLICY` | Selecionada. |
| Quantidade de TUG | `outlets/residential.py`; inteiro e Ledger | Critério por ambiente e `ROUND_CEILING` | Selecionada. |
| Potência de TUG | `outlets/residential.py`; potência e Ledger | Primeiros pontos de maior potência e pontos padrão | Selecionada. |
| Previsão por ambiente | `load_forecast/environment.py`; parcelas, total e Ledger | Soma de iluminação, TUG e carga específica | Selecionada no caso composto. |
| Divisão lógica | `circuits/residential.py`; circuitos e Ledger | Iluminação/TUG agrupadas e uma TUE por circuito | Selecionada no caso composto. |
| Corrente aparente | `currents/residential.py`; `CorrenteA` e Ledger | `I = S / U` | Selecionada isoladamente e no fluxo composto. |
| Previsão agregada do projeto | `load_forecast/environment.py`; total do projeto | Soma dos ambientes | Não selecionada: redundante com a soma já exercitada. |
| Condutor preliminar | `conductors/residential.py`; seção ou bloqueio | Exige conjunto parametrizado autorizado | Excluída: política padrão bloqueada e sem dados profissionais no repositório. |
| Queda de tensão | pacote sem algoritmo implementado | Inexistente | Excluída: não há resultado real a referenciar. |
| Disjuntores | pacote sem algoritmo implementado | Inexistente | Excluída: fora do produto atual. |
| JSON, CSV, gráficos e relatórios | adaptadores | Serialização/apresentação | Excluídos: não são novos cálculos de engenharia para esta bancada. |

## Estrutura das fixtures

O arquivo `tests/reference_cases/fixtures/reference_cases.json` usa JSON e
Decimals em texto. A raiz possui `fixture_schema_version` e `cases`. Cada caso
contém:

- `case_id`, título, capacidade e propósito;
- `inputs` e `expected` explícitos;
- `derivation` e `formula` escritas para revisão;
- `parameter_sources` e `repository_references`;
- `ledger_expectations` limitadas a `ledger`, `formula`, `rule_code`,
  `rule_source`, `result` e `input_values`;
- `review_notes` e `review_status`;
- metadados esperados somente quando necessários.

Não há timestamps, caminhos absolutos, UUIDs, aleatoriedade ou resultados
gerados no teste. Os IDs são estáveis e começam com `REF-`.

## Casos selecionados e derivações

### `REF-SPECIFIC-UNIT-001`

- Entrada: 1.250 VA por unidade e quantidade 3.
- Fórmula: `P_carga_total = P_unitaria * quantidade`.
- Derivação: `1250 * 3 = 3750 VA`.
- Esperado: `3750 VA`.
- Referência: `ECOP-SPECIFIC-LOAD-TOTAL`.

### `REF-LOAD-SUM-001`

- Entradas: `1200 * 2 = 2400 VA` e `800 * 1 = 800 VA`.
- Fórmula: `P_especificas = soma(P_carga_total_i)`.
- Derivação: `2400 + 800 = 3200 VA`.
- Esperado: `3200 VA`.
- Referência: `ECOP-SPECIFIC-LOAD-TOTAL`.

### `REF-LIGHTING-001`

- Entrada: área de 10 m².
- Parâmetros explícitos: base de 6 m²/100 VA e bloco de 4 m²/60 VA.
- Derivação: `100 + floor((10 - 6) / 4) * 60 = 160 VA`.
- Esperado: `160 VA`.
- Referência compacta existente: `NBR5410-9.5.2.1.2`.

### `REF-TUG-QUANTITY-001`

- Entrada: cozinha com perímetro de 7,1 m.
- Parâmetro explícito: passo de 3,5 m.
- Derivação: `ceil(7.1 / 3.5) = 3`.
- Esperado: `3 pontos`.
- Referência compacta existente: `NBR5410-9.5.2.2.1`.

### `REF-TUG-POWER-001`

- Entrada: quatro TUG em cozinha.
- Parâmetros explícitos: três primeiros pontos a 600 VA e demais a 100 VA.
- Derivação: `3 * 600 + 1 * 100 = 1900 VA`.
- Esperado: `1900 VA`.
- Referência compacta existente: `NBR5410-9.5.2.2.2`.

### `REF-CURRENT-001`

- Entradas: `S = 1200 VA` e `U = 120 V`.
- Fórmula: `I = S / U`.
- Derivação: `1200 / 120 = 10 A`.
- Esperado: `10 A`, usando tensão declarada no circuito.
- Referência: `ECOP-CIRCUIT-APPARENT-CURRENT`.

### `REF-COMPOSITE-001`

- Ambiente: sala de 10 m², perímetro de 10 m e TUE de 1.000 VA em 100 V.
- Iluminação: `100 + 60 = 160 VA`.
- TUG: `ceil(10 / 5) = 2` pontos e `2 * 100 = 200 VA`.
- TUE: `1000 * 1 = 1000 VA`.
- Total do ambiente: `160 + 200 + 1000 = 1360 VA`.
- Circuitos: `160 VA`, `200 VA` e `1000 VA`.
- Correntes em 100 V: `1.6 A`, `2 A` e `10 A`.
- Ledgers verificados: total do ambiente, resumo da divisão e corrente da TUE.

### `REF-QUANTITY-MAX-001`

- Entrada: `0.001 VA` e quantidade `1_000_000`.
- Origem da fronteira: `MAX_LOAD_QUANTITY` em `numeric_safety.py`.
- Derivação: `0.001 * 1000000 = 1000 VA`.
- Esperado: `1000 VA`.
- Metadado observado: `maximum_quantity = 1000000`.
- Limite classificado somente como segurança computacional.

## Metodologia de independência

As contas e resultados esperados estão escritos na fixture. O teste não chama o
motor para preparar ou atualizar esses valores e não importa constantes para
reconstruir o algoritmo. Quando um parâmetro é necessário, seu valor é repetido
explicitamente e sua origem é indicada.

Somente depois do carregamento e validação da fixture o teste chama o motor real
para obter o resultado observado. No caso de fronteira, `MAX_LOAD_QUANTITY` é
importado apenas para observar e conferir a identidade do teto vigente; a
constante não participa da derivação matemática esperada, que permanece escrita
como `0.001 * 1000000 = 1000`. Divergências apresentam o `case_id`.

## Cobertura do Calculation Ledger

Cada expectativa localiza exatamente um passo pela combinação estável da
expressão da fórmula com o código e a fonte da regra. Nenhum passo é selecionado
por índice ou posição na tupla. Ausência ou ambiguidade falha com `case_id`, nome
do Ledger, fórmula, código da regra e quantidade de correspondências.

Depois de localizar o passo único, os testes conferem apenas campos estáveis:

- fórmula exata do passo escolhido;
- resultado numérico;
- entradas relevantes;
- código e fonte da referência aplicada;
- presença de justificativa técnica.

Não são comparados timestamp, UUID, texto visual completo ou ordem sem contrato.
Campos futuros da ADR 0009 não são exigidos.

## Validação da fixture

O contrato de teste rejeita:

- `case_id` duplicado ou instável;
- campo obrigatório ausente ou extra no caso e em cada expectativa de Ledger;
- resultado Decimal vazio, inválido ou não finito;
- derivação ou fórmula vazia;
- fontes e referências ausentes;
- status de revisão desconhecido;
- timestamps, campos não determinísticos e caminhos absolutos.

Esse validador existe somente em `tests/reference_cases`; não cria um framework
de domínio ou contrato de produção.

## Casos rejeitados

- Condutores: a política padrão está deliberadamente bloqueada sem dados
  oficiais/licenciados parametrizados. Dados demonstrativos de testes não foram
  promovidos a referência do projeto.
- Queda de tensão e disjuntores: não possuem algoritmo implementado.
- Agregação separada de projeto: acrescentaria pouco ao caso composto nesta
  bancada pequena.
- Saídas visuais e serialização: permanecem protegidas pelos testes específicos,
  snapshots e propriedades existentes.

## Relação com os testes existentes

Os casos de referência complementam, sem substituir:

- testes unitários, que cobrem exemplos, erros e contratos locais;
- testes de integração, que atravessam camadas;
- Hypothesis, que explora famílias de entradas e invariantes;
- snapshots, que protegem contratos textuais.

Hypothesis pode encontrar exemplos novos; esta bancada conserva poucos pontos
humanamente revisáveis com derivação explícita.

## Relação com as ADRs

- ADR 0008: todos os resultados físicos usam `Decimal`, sem arredondamento
  visual novo e sem `float` na derivação.
- ADR 0009: os casos ainda não possuem fingerprints. Na Fase 23H, depois da
  implementação, eles poderão verificar estabilidade e diferenciação dos
  fingerprints sem transformar hash em prova de correção.

## Revisão e atualização

As oito derivações foram conferidas na revisão direta e todos os casos estão em
`human_reviewed`. Esse estado registra revisão interna do projeto. Ele não
certifica a implementação, não constitui validação oficial da ABNT NBR 5410 e
não equivale a `approved_as_project_reference_case`, estado formal distinto que
permanece sem uso nesta fase.

Quando fórmula, parâmetro ou política mudar:

1. revisar a motivação da mudança e a referência permitida;
2. refazer manualmente a derivação afetada;
3. revisar o diff da fixture antes de aceitar novo esperado;
4. executar os testes focados e a suíte completa;
5. obter nova revisão humana.

Um caso pode conter erro humano. Sua aprovação é uma referência interna do
projeto, não certificação oficial. Hashes futuros somente identificarão o
conteúdo; não provarão que a conta está correta.

## Limitações e riscos

- Os parâmetros normativos foram lidos das políticas existentes, sem auditoria
  externa ou reprodução de tabelas protegidas.
- O conjunto pequeno não cobre todas as combinações de ambientes e cargas.
- Parte das expectativas do Ledger depende de fórmulas e nomes contratuais
  atuais; mudanças intencionais exigirão revisão.
- O caso composto atravessa o domínio e o motor, mas não testa Streamlit.
- Não há caso de condutor, queda de tensão, proteção ou fases.

## Validações

- Casos focados após a revisão: 21 testes passaram em 1,475 s de tempo de
  parede.
- Suíte completa: 858 testes passaram em 114,88 s.
- Black: 139 arquivos permaneceriam inalterados.
- Ruff: todas as verificações passaram.
- MyPy: nenhum problema em 138 arquivos.
- MkDocs strict: concluído; apenas o aviso upstream conhecido do Material for
  MkDocs sobre o futuro MkDocs 2.0 foi exibido.
- `git diff --check`: concluído sem saída.
- Verificador Git: concluído na branch correta, sem staging e com relação
  `main...HEAD` igual a `0 0`.
- Diffs protegidos: vazios em `src/`, `pyproject.toml`, `uv.lock`, `.github/` e
  `.streamlit/`.

A revisão humana interna das oito derivações foi concluída. A eventual promoção
para referência formal do projeto permanece uma decisão posterior e separada.
