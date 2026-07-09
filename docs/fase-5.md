# Fase 5 - Corrente por Circuito

## Objetivo

Calcular a corrente aparente de cada circuito logico sugerido na Fase 4,
usando potencia aparente total em VA e tensao nominal em V.

Esta fase nao dimensiona cabos, disjuntores, DR, DPS, eletrodutos ou queda de
tensao.

## Decisao sobre tensao do circuito

A tensao usada no calculo segue esta prioridade:

1. `SuggestedCircuit.tensao_v`, quando informada diretamente no circuito.
2. Tensao declarada nas cargas associadas ao circuito, quando todas as tensoes
   informadas forem iguais.
3. `Projeto.tensao_padrao_v`, quando declarada no projeto.

Se nenhuma tensao puder ser determinada, o calculo e rejeitado com erro claro.
Se houver tensoes divergentes nas cargas associadas, o calculo tambem e
rejeitado.

## Formula

`I = S / U`

Onde:

- `I`: corrente aparente em A;
- `S`: potencia aparente total do circuito em VA;
- `U`: tensao nominal usada no circuito em V.

## Arquivos criados

- `engineering/currents/residential.py`: calcula corrente aparente por circuito
  e por resultado de divisao de circuitos.
- `engineering/currents/__init__.py`: exporta a API publica do modulo.
- `tests/unit/engineering/test_circuit_current.py`: cobre corrente por tipo de
  circuito, resolucao de tensao, ledger e entradas invalidas.

## Arquivos alterados

- `domain/entities/projeto.py`: adiciona `tensao_padrao_v` opcional.
- `application/dto/projeto_dto.py`: adiciona `tensao_padrao_v` como entrada
  simples.
- `application/use_cases/criar_projeto_residencial.py`: converte
  `tensao_padrao_v` para `TensaoV`.
- `engineering/circuits/residential.py`: adiciona `tensao_v` opcional em
  `SuggestedCircuit`.
- `standards/nbr5410/references.py`: registra a referencia interna
  `ECOP-CIRCUIT-APPARENT-CURRENT`.
- `standards/nbr5410/version.py`: atualiza a versao da politica para `v0.4`.
- `standards/nbr5410/assumptions.py`: registra hipoteses e limitacoes da Fase 5.

## Calculation Ledger

Cada calculo registra:

- identificacao do circuito;
- tipo do circuito;
- potencia total em VA;
- tensao usada em V;
- origem da tensao;
- substituicao numerica;
- formula;
- resultado em A;
- justificativa tecnica;
- referencia interna aplicada.

## Hipoteses e limitacoes

- A corrente calculada e aparente.
- O calculo usa apenas `PotenciaVA`, `TensaoV` e `CorrenteA`.
- A tensao padrao do projeto e opcional; quando ausente, deve haver tensao no
  circuito ou nas cargas associadas.
- Corrente calculada nao implica dimensionamento de protecao.
- Corrente calculada nao implica dimensionamento de condutor.
- Nao ha queda de tensao nesta fase.
- Nao ha DR, DPS ou eletrodutos nesta fase.

## Proxima fase sugerida

Com corrente por circuito disponivel, o projeto fica pronto para iniciar uma
fase futura de dimensionamento de condutores e, depois, dispositivos de
protecao. Essas etapas devem continuar separadas, parametrizadas e auditaveis
no Calculation Ledger.
