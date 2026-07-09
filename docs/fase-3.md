# Fase 3 - Cargas de Uso Especifico (TUE)

## Objetivo

Implementar a entrada e a agregacao deterministica de cargas de uso especifico
em ambientes residenciais, sem dividir circuitos e sem dimensionar cabos,
disjuntores ou queda de tensao.

## Gates resolvidos

### Gate 1 - Metadados da NBR 5410

A estrutura adotada para `standards/nbr5410` fica assim:

- `version.py`: registra a edicao normativa adotada, a data de verificacao da
  fonte, a versao da politica interna, as capacidades implementadas e a
  indicacao explicita de que a NBR 5410 completa nao esta implementada.
- `references.py`: mantem referencias compactas para clausulas normativas e
  regras internas usadas no Calculation Ledger.
- `assumptions.py`: concentra hipoteses e limitacoes do MVP.
- `residential.py`: armazena apenas parametros versionados consumidos por
  algoritmos deterministicos.

Edicao adotada no MVP: `ABNT NBR 5410:2004 Versao Corrigida:2008`.

## Gate 2 - Semantica de Carga.potencia_va

Decisao formal:

- `Carga.potencia_va` representa a potencia aparente unitaria da carga.
- `Carga.quantidade` representa o numero de unidades iguais.
- Potencia total declarada da carga: `potencia_va * quantidade`.
- O MVP aceita VA como entrada principal para cargas especificas.
- Conversoes de W para VA nao sao feitas automaticamente, pois exigem fator de
  potencia informado e validado.

Essa decisao esta refletida na entidade `Carga`, no `CargaDTO` e no motor de
cargas especificas.

## Arquivos criados

- `engineering/specific_loads/residential.py`: valida cargas TUE/equipamento
  especifico e calcula a potencia aparente total declarada.
- `engineering/specific_loads/__init__.py`: exporta a API publica do modulo.
- `tests/unit/engineering/test_specific_loads.py`: cobre carga unitaria,
  multiplas cargas, tensao opcional, entradas invalidas e ledger.

## Arquivos alterados

- `domain/enums.py`: adiciona `TipoCarga.EQUIPAMENTO_ESPECIFICO`.
- `domain/entities/carga.py`: documenta a semantica de potencia unitaria e
  expoe `potencia_total_va()`.
- `application/dto/carga_dto.py`: documenta que a entrada principal e VA
  unitario.
- `engineering/load_forecast/environment.py`: soma cargas especificas
  declaradas quando existirem e adiciona agregacao por projeto.
- `standards/nbr5410/version.py`: formaliza edicao normativa, fonte, versao da
  politica e capacidades.
- `standards/nbr5410/references.py`: registra referencias internas para TUE e
  agregacao de projeto.
- `standards/nbr5410/assumptions.py`: registra hipoteses e limitacoes da Fase 3.
- Testes existentes foram atualizados para a nova parcela de carga.

## Funcionamento do calculo

Para cada carga especifica:

`P_carga_total = P_unitaria * quantidade`

Depois, o ambiente soma:

`P_total = P_iluminacao + P_tug + P_especificas`

Quando o ambiente nao possui TUE ou equipamento especifico declarado, a previsao
continua usando apenas iluminacao e TUG.

## Uso do Calculation Ledger

O ledger registra:

- entradas: nome da carga, tipo, potencia aparente unitaria, quantidade e
  tensao opcional;
- formula: multiplicacao da potencia unitaria pela quantidade;
- regra aplicada: referencia interna `ECOP-SPECIFIC-LOAD-TOTAL`;
- resultado: potencia total declarada por carga e potencia total agregada;
- justificativa tecnica: dado declarado pelo projetista, sem conversao W para VA.

## Hipoteses e limitacoes

- TUE e equipamento especifico sao cargas declaradas pelo projetista.
- Tensao nominal e opcional nesta fase e nao participa do calculo.
- Nao ha fator de potencia automatico.
- Nao ha demanda, simultaneidade, circuito dedicado, cabos, disjuntores ou
  queda de tensao.
- A NBR 5410 completa permanece fora do escopo implementado.

## Proxima fase sugerida

A base esta pronta para iniciar divisao de circuitos, desde que a proxima fase
defina explicitamente:

- criterios de agrupamento por tipo de carga;
- tratamento de TUE em circuito exclusivo quando aplicavel;
- relacao entre cargas declaradas, corrente, tensao e protecao;
- novas referencias normativas e testes de borda.
