# Fase 24C-2 - corrente conforme ligacao suportada

## Objetivo

A Fase 24C-2 introduz no core o calculo de corrente aparente a partir de uma
ligacao de circuito explicitamente declarada e da tensao nominal resolvida na
Fase 24C-1.

Esta etapa nao substitui o motor historico de corrente. Ela adiciona um caminho
explicito para topologias cuja interpretacao eletrica e inequivoca no modelo atual.

## Contrato publico

O modulo `engineering/currents/connection_current.py` expoe:

- `calcular_corrente_circuito_por_ligacao`.

A funcao recebe:

- um `SuggestedCircuit`;
- uma `LigacaoCircuito`;
- um `SistemaAlimentacao`.

O resultado reutiliza o contrato existente `CircuitCurrentResult`.

## Topologias suportadas

A formula `I = S / U` e aplicada somente quando a topologia esta representada
de forma inequivoca pelo modelo:

- `1F+N`: usa a tensao fase-neutro resolvida pela Fase 24C-1;
- `2F` sem neutro: usa a tensao fase-fase resolvida pela Fase 24C-1.

## Topologias nao suportadas

Ligacoes com tres fases sem neutro possuem tensao nominal fase-fase resolvivel
na Fase 24C-1, mas a corrente nao e calculada nesta etapa.

O modelo atual nao declara que a carga seja trifasica balanceada e a 24C-2
nao introduz a formula trifasica com fator raiz de tres.

Ligacoes multifase com neutro permanecem bloqueadas pelo contrato da 24C-1
enquanto o modelo nao representar de forma inequivoca qual relacao de tensao
a carga utiliza.

## Ordem das validacoes

O fluxo de calculo e:

1. resolver a tensao pela ligacao e pelo sistema de alimentacao;
2. confirmar que a topologia possui formula de corrente suportada;
3. validar compatibilidade com tensoes declaradas no circuito ou nas cargas;
4. calcular `I = S / U`;
5. registrar o resultado no ledger.

Essa ordem garante que uma topologia nao suportada, como `3F`, seja rejeitada
como tal antes de qualquer conflito secundario de tensao declarada.

## Compatibilidade de tensao declarada

Quando o circuito ou uma carga declarada possui tensao explicita, ela deve ser
compativel com a tensao determinada pela ligacao.

Por exemplo, uma carga declarada em 220 V nao pode ser calculada como `1F+N`
em um sistema cuja tensao fase-neutro seja 127 V.

## Rastreabilidade

O ledger registra:

- identificacao e tipo do circuito;
- potencia aparente total;
- topologia da ligacao;
- fases utilizadas;
- uso de neutro;
- tipo e valor da tensao resolvida;
- origem dos dados do sistema de alimentacao;
- substituicao numerica da formula;
- resultado da corrente aparente;
- referencia interna `ECOP-CIRCUIT-APPARENT-CURRENT`.

## Compatibilidade

O motor historico em `engineering/currents/residential.py` permanece intocado.

A 24C-2 reutiliza `CircuitCurrentResult`, preservando o contrato ja consumido
pelas etapas de engenharia existentes.

## Fora do escopo

A Fase 24C-2 nao implementa:

- corrente trifasica;
- fator raiz de tres;
- hipotese de carga trifasica balanceada;
- selecao automatica de fases;
- balanceamento manual ou automatico;
- integracao automatica com `PlanoLigacoesCircuitos`;
- protecao ou polos de disjuntor;
- queda de tensao;
- dimensionamento final de condutores;
- alteracoes no JSON;
- alteracoes na interface Streamlit;
- novas regras normativas.

## Validacao

Os testes da fase cobrem:

- corrente em `1F+N`;
- corrente em `2F` sem neutro;
- carga declarada em 220 V ligada corretamente em duas fases;
- rejeicao de tensao declarada incompatível;
- rejeicao de tensao direta do circuito incompatível;
- rejeicao de corrente trifasica;
- precedencia da rejeicao de topologia `3F` sobre conflito de tensao;
- rastreabilidade do ledger;
- rejeicao de circuito invalido.

Tambem permanecem protegidas as regressoes da Fase 24C-1, do motor historico
de corrente e da preparacao de condutores.

## Proximo passo

A Fase 24C-3 integrara o calculo ao `PlanoLigacoesCircuitos`, tratando de forma
explicita planos parciais ou obsoletos, sem antecipar balanceamento das Fases
24D e 24E.
