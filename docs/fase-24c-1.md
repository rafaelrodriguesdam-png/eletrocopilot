# Fase 24C-1 — resolução de tensão pela ligação

## Objetivo

A Fase 24C-1 introduz no core uma resolução determinística da tensão nominal
associada a uma `LigacaoCircuito` validada contra um `SistemaAlimentacao`.

Esta etapa prepara a Fase 24C sem alterar o cálculo de corrente existente.

## Contrato público

O módulo `engineering/currents/connection_voltage.py` expõe:

- `CircuitConnectionVoltageKind`;
- `CircuitConnectionVoltageResolution`;
- `resolver_tensao_ligacao_circuito`.

`CircuitConnectionVoltageKind` distingue as relações nominais:

- `FASE_NEUTRO`;
- `FASE_FASE`.

`CircuitConnectionVoltageResolution` registra de forma imutável:

- a ligação usada;
- a tensão resolvida;
- o tipo de relação de tensão.

## Regras implementadas

A resolução usa apenas dados explicitamente presentes na ligação e na
alimentação:

- uma fase com neutro resolve para `tensao_fase_neutro_v`;
- duas fases sem neutro resolvem para `tensao_fase_fase_v`;
- três fases sem neutro resolvem para `tensao_fase_fase_v`;
- ligações multifase com neutro são rejeitadas no modelo atual.

Antes de resolver a tensão, a ligação é validada contra o sistema de
alimentação. Fases indisponíveis e uso de neutro não disponibilizado são
rejeitados.

## Limite semântico de ligações trifásicas

Resolver três fases sem neutro para a tensão fase-fase significa somente que a
tensão nominal entre condutores de fase é conhecida.

A Fase 24C-1 **não** define fórmula de corrente trifásica, não introduz fator
`√3` e não assume carga trifásica balanceada.

Ligações com múltiplas fases e neutro permanecem bloqueadas porque o contrato
atual não identifica de forma inequívoca qual relação de tensão a carga
utiliza.

## Compatibilidade

O motor anterior em `engineering/currents/residential.py` permanece
inalterado. Sua precedência histórica de tensão e o cálculo existente não são
substituídos nesta subfase.

A integração da nova resolução com o cálculo de corrente pertence às próximas
subfases da 24C.

## Fora do escopo

A 24C-1 não implementa:

- cálculo de corrente conforme a ligação;
- fórmula trifásica;
- seleção automática de fases;
- balanceamento manual ou automático;
- polos de proteção;
- dimensionamento de disjuntores;
- queda de tensão;
- dimensionamento final de condutores;
- alteração de JSON ou schema;
- alteração da interface Streamlit;
- nova regra normativa.

## Validação

Os testes da subfase cobrem:

- uma fase com neutro;
- duas fases sem neutro;
- três fases sem neutro;
- rejeição de ligações multifase com neutro;
- fase indisponível;
- neutro indisponível;
- tipos inválidos;
- regressão do cálculo de corrente anterior;
- regressão dos contratos de ligação existentes.

## Próximo passo

A Fase 24C-2 poderá calcular corrente para topologias explicitamente
suportadas usando a tensão resolvida nesta etapa, sem antecipar o
balanceamento das Fases 24D e 24E.
