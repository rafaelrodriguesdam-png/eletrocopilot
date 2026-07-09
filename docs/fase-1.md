# Fase 1

## Objetivo

Consolidar fundamentos de dominio para grandezas fisicas e rastreabilidade de
calculos, sem implementar regras da ABNT NBR 5410.

## Value Objects

Arquivo: `src/eletrocopilot/domain/value_objects/physical_quantities.py`

Grandezas implementadas:

- `AreaM2`
- `PerimetroM`
- `ComprimentoM`
- `PotenciaVA`
- `PotenciaW`
- `TensaoV`
- `CorrenteA`
- `BitolaCondutorMM2`
- `QuedaTensaoPercentual`

Esses objetos sao imutaveis, usam `Decimal`, carregam unidade explicita e
validam apenas restricoes fisicas estruturais. Eles nao restringem bitolas a
valores comerciais, nao aplicam limites normativos e nao executam calculos.

## Calculation Ledger

Arquivo: `src/eletrocopilot/engineering/memorial/calculation_ledger.py`

Estruturas implementadas:

- `LedgerValue`: valor nomeado usado como entrada ou resultado.
- `Formula`: expressao textual e variaveis usadas em um passo.
- `AppliedRule`: referencia a regra, politica, premissa ou clausula aplicada.
- `CalculationStep`: passo auditavel com entradas, formula, resultado e
  justificativa tecnica.
- `CalculationLedger`: colecao imutavel de passos rastreaveis.

O Ledger registra evidencias de calculo. Ele nao calcula e nao contem texto
normativo protegido.

## Testes

Arquivos:

- `tests/unit/domain/test_physical_quantities.py`
- `tests/unit/engineering/test_calculation_ledger.py`

Os testes cobrem criacao valida, imutabilidade, limites fisicos, entradas
invalidas, conversao para ledger e integridade dos passos de rastreabilidade.

## Prontidao

A base esta pronta para receber algoritmos deterministicos de previsao de
carga. A proxima fase deve usar os Value Objects como entradas e gerar
`CalculationStep` para cada decisao tecnica relevante.
