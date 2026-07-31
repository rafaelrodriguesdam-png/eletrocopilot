# Fase 4 - Divisao de Circuitos


> **Atualização posterior — Fase 23J:** o identificador `CIR-TUG-01`
> descrito nesta página registra o contrato histórico da Fase 4. A política
> atual o substitui por `CIR-TUG-GER-01` e `CIR-TUG-CS-01`, separando o grupo
> cozinha/serviço dos ambientes gerais. Os circuitos continuam preliminares.

## Objetivo

Implementar a primeira versao deterministica de divisao logica de circuitos
residenciais, usando a previsao de carga das fases anteriores e as cargas
declaradas no dominio.

Esta fase nao dimensiona condutores, nao seleciona disjuntores, nao calcula
corrente de protecao e nao verifica queda de tensao.

## Decisoes arquiteturais

### Circuito sugerido no motor

A estrutura `SuggestedCircuit` foi criada no motor de engenharia, nao na
entidade persistente `Circuito`.

Motivo: o resultado desta fase ainda e uma sugestao logica. A entidade de
dominio `Circuito` continua simples ate que as proximas fases definam corrente,
condutor, protecao e queda de tensao.

### Tipo de circuito

Foi criado `TipoCircuito` com:

- `ILUMINACAO`;
- `TOMADAS_USO_GERAL`;
- `USO_ESPECIFICO`.

Nao foi criado `MISTO`, porque a politica atual nao mistura iluminacao, TUG e
uso especifico. Criar esse valor agora abriria uma opcao que o motor nao usa.

### Politica residencial inicial

A politica `RESIDENTIAL_CIRCUIT_DIVISION_POLICY` define:

- iluminacao agrupada em um circuito logico inicial;
- TUG agrupadas em um circuito logico inicial;
- cada TUE ou equipamento especifico declarado em circuito proprio;
- nenhuma selecao de cabo ou protecao;
- nenhuma verificacao de corrente ou queda de tensao.

Essa politica e registrada como regra interna do EletroCopilot:
`ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING`.

## Funcionamento

Para cada ambiente, o motor reutiliza a previsao de carga:

- potencia minima de iluminacao;
- potencia minima de TUG;
- cargas especificas declaradas.

Depois cria:

- `CIR-ILU-01`: circuito logico de iluminacao;
- `CIR-TUG-01`: circuito logico de tomadas de uso geral;
- `CIR-ESP-01`, `CIR-ESP-02`, ...: um circuito por carga TUE/equipamento
  especifico declarado.

Potencia total de cada circuito:

`P_circuito = soma(P_carga_i)`

As cargas declaradas como `ILUMINACAO` ou `TUG` tambem entram no circuito do
tipo correspondente como cargas adicionais declaradas.

## Calculation Ledger

O ledger registra, para cada circuito:

- identificacao;
- tipo;
- ambientes atendidos;
- quantidade de cargas associadas;
- potencia associada por carga;
- formula de agregacao;
- regra interna aplicada;
- potencia total do circuito;
- justificativa tecnica.

O resultado geral tambem possui um passo de resumo com a potencia total
organizada em circuitos.

## Hipoteses e limitacoes

- A Fase 4 sugere apenas agrupamento logico.
- A sugestao nao garante dimensionamento final.
- Nao escolhe condutor.
- Nao escolhe dispositivo de protecao.
- Nao verifica queda de tensao.
- Nao otimiza quantidade de circuitos por corrente, distancia ou queda de
  tensao.
- Para cargas especificas com `quantidade > 1`, o MVP mantem a declaracao em um
  circuito sugerido unico. A separacao por unidade depende de decisao de projeto
  e sera tratada em fase futura.
- Cargas declaradas como `OUTRA` sao rejeitadas nesta fase, pois ainda nao ha
  politica segura para classifica-las.

## Testes

Foram adicionados testes para:

- circuito de iluminacao;
- circuito de TUG;
- circuito de TUE;
- multiplos ambientes;
- multiplas cargas especificas;
- cargas declaradas de iluminacao e TUG;
- potencia total do circuito;
- ledger por circuito e resumo;
- entradas invalidas.

## Proxima fase sugerida

Com a divisao logica pronta, a proxima etapa tecnica natural e calcular corrente
por circuito. Depois disso, podem vir dimensionamento de condutores, protecao e
queda de tensao, sempre com regras parametrizadas, versionadas e rastreadas no
Calculation Ledger.
