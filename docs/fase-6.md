# Fase 6 - Preparacao para Dimensionamento de Condutores

## Objetivo

Preparar os dados necessarios para uma futura etapa de dimensionamento de
condutores, sem selecionar automaticamente cabos, secoes, disjuntores, queda de
tensao, DR, DPS ou eletrodutos.

## Revisao da Fase 5

A Fase 5 ja entrega, por circuito:

- identificacao;
- tipo do circuito;
- potencia total em VA;
- tensao usada em V;
- corrente aparente em A;
- origem da tensao;
- ledger do calculo.

Esses dados sao necessarios, mas nao suficientes para dimensionar condutores.

## Por que corrente nao basta

Um cabo nao deve ser escolhido apenas pela corrente calculada. A capacidade de
conducao e a secao admissivel dependem tambem do contexto fisico da instalacao,
como:

- material do condutor;
- tipo de isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- temperatura ambiente;
- agrupamento de circuitos;
- comprimento do circuito;
- secao minima aplicavel;
- capacidade de conducao;
- criterios normativos aplicaveis.

Ignorar esses dados pode levar a sobreaquecimento, escolha incorreta de secao,
incompatibilidade com protecao, queda de tensao excessiva e falsa sensacao de
conformidade.

## Modelagem criada

### Enums

Foram adicionados enums de dominio para coletar criterios:

- `MaterialCondutor`;
- `TipoIsolacao`;
- `MetodoInstalacao`;
- `NumeroCondutoresCarregados`;
- `TipoInstalacao`.

Esses enums sao categorias internas de entrada. O mapeamento para tabelas,
fatores e requisitos normativos pertence a uma fase futura.

### CriteriosInstalacaoCondutor

`CriteriosInstalacaoCondutor` captura:

- material;
- isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- tipo de instalacao;
- temperatura ambiente;
- quantidade de circuitos agrupados;
- comprimento opcional;
- criterios normativos aplicaveis;
- observacoes.

Esse modelo nao contem capacidade de conducao e nao contem secao selecionada.

### Preparacao do dimensionamento

`preparar_dimensionamento_condutor()` associa:

- resultado de corrente do circuito;
- criterios de instalacao do condutor;
- ledger de preparacao.

O resultado deixa `secao_condutor_selecionada_mm2 = None` de forma explicita.

## Calculation Ledger

O ledger registra:

- identificacao e tipo do circuito;
- corrente aparente;
- potencia e tensao;
- material;
- isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- tipo de instalacao;
- temperatura ambiente;
- agrupamento;
- comprimento opcional;
- criterio interno aplicado.

O resultado registrado e: `nao calculada nesta fase`.

## Hipoteses do MVP

- A fase aceita criterios de instalacao como dados declarados.
- Temperatura ambiente e validada apenas como faixa fisicamente plausivel.
- Criterios normativos podem ser anotados como textos curtos para rastreio.
- Nenhum fator de correcao e aplicado.
- Nenhuma tabela de capacidade e aplicada.
- Nenhuma secao minima e inferida automaticamente.

## Riscos se criterios forem ignorados

- Cabo subdimensionado por metodo de instalacao inadequado.
- Temperatura ou agrupamento reduzindo capacidade real sem ser considerado.
- Material e isolacao incompativeis com a corrente ou ambiente.
- Futuro disjuntor incompativel com o cabo.
- Queda de tensao fora de limite em circuitos longos.
- Relatorio apresentando conformidade sem base tecnica suficiente.

## Proxima fase sugerida

A base esta pronta para uma fase futura de dimensionamento preliminar de
condutores. Antes dela, sera necessario definir:

- quais tabelas e criterios da edicao adotada da NBR 5410 serao parametrizados;
- como obter capacidade de conducao;
- como aplicar fatores de temperatura e agrupamento;
- como obter secao minima;
- como registrar cada decisao no Calculation Ledger.
