# Fase 1.5

## Objetivo

Alinhar entidades, DTOs e Value Objects antes de iniciar regras normativas da
ABNT NBR 5410.

## Campos Migrados

As entidades de dominio passaram a usar Value Objects nas grandezas fisicas:

- `Ambiente.area_m2`: `Decimal` para `AreaM2`.
- `Ambiente.perimetro_m`: `Decimal | None` para `PerimetroM | None`.
- `Carga.potencia_va`: `Decimal` para `PotenciaVA`.
- `Carga.tensao_v`: `Decimal | None` para `TensaoV | None`.

`Carga.quantidade` permanece `int`, pois representa contagem e nao grandeza
fisica com unidade.

## Decisao de Fronteira

DTOs mantem tipos simples e serializaveis, como `Decimal` e `int`, porque
representam dados vindos de formulario, API, arquivo ou futura interpretacao por
IA.

Casos de uso convertem DTOs para Value Objects antes de criar entidades de
dominio. Assim, o dominio nao recebe grandezas fisicas sem unidade explicita.

## Fora do Escopo

Esta fase nao implementa calculos eletricos, regras da ABNT NBR 5410, IA,
banco de dados, interface Streamlit ou PDF.

## Prontidao

A base esta pronta para os primeiros algoritmos deterministicos de previsao de
carga, desde que esses algoritmos recebam Value Objects e registrem seus passos
no Calculation Ledger.
