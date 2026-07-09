# Fase 7 - Dimensionamento Preliminar de Condutores

## Objetivo

Implementar uma primeira selecao deterministica e rastreavel de secao
preliminar de condutor, usando a corrente aparente calculada na Fase 5 e os
criterios de instalacao coletados na Fase 6.

Esta fase nao dimensiona disjuntores, nao calcula queda de tensao, nao verifica
DR, DPS, eletrodutos, curto-circuito, seletividade ou coordenacao completa de
protecao.

## Analise tecnica

### Dados ja disponiveis

O projeto ja possui os dados minimos para iniciar uma estrutura de
dimensionamento:

- corrente aparente do circuito em `CorrenteA`;
- potencia total do circuito em `PotenciaVA`;
- tensao nominal usada no circuito em `TensaoV`;
- criterios de instalacao em `CriteriosInstalacaoCondutor`;
- value object `BitolaCondutorMM2`;
- `CalculationLedger` para rastreabilidade.

Esses dados sao necessarios, mas ainda nao bastam para uma selecao profissional
de cabo.

### Dados que precisam ser parametrizados

Para uso profissional, ainda precisam ser parametrizados a partir de exemplar
oficial/licenciado da ABNT NBR 5410:

- tabelas de capacidade de conducao de corrente;
- correspondencia entre metodo de instalacao interno e metodo normativo;
- numero de condutores carregados aplicavel;
- secoes minimas por tipo de circuito e material;
- fatores de correcao por temperatura;
- fatores de correcao por agrupamento;
- criterios de material, isolacao e tipo de instalacao;
- criterios complementares para neutro e condutor de protecao, quando
  aplicaveis.

Sem esses dados, o software nao deve apresentar a selecao como conclusao de
dimensionamento profissional.

## Decisao arquitetural

A politica padrao de dimensionamento preliminar foi criada sem linhas de
capacidade parametrizadas e com `dados_oficiais_parametrizados = False`.
Portanto, ela bloqueia a selecao por padrao.

Essa escolha evita embutir valores normativos sem fonte controlada e impede que
o MVP produza resultado com aparencia de conformidade tecnica sem base
auditavel.

## Politica demonstrativa

Os testes usam uma politica demonstrativa explicita para exercitar o algoritmo.
Esses dados:

- sao marcados como nao profissionais;
- usam fonte `POLITICA_DE_TESTE_NAO_PROFISSIONAL`;
- exigem `permitir_dados_demonstrativos=True`;
- existem apenas para validar fluxo, ordenacao, rejeicoes e ledger.

Dados demonstrativos nao devem ser usados em producao, relatorios tecnicos ou
validacao de projeto real.

## Implementacao

### ResidentialConductorPreliminarySizingPolicy

Representa a politica parametrizada para selecao preliminar. Ela contem:

- referencia interna aplicada;
- linhas de capacidade de conducao;
- indicador de dados oficiais parametrizados;
- limitacoes associadas.

### ConductorAmpacityRow

Representa uma linha parametrizada de capacidade de conducao, incluindo:

- material;
- tipo de isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- tipo de instalacao;
- secao em `BitolaCondutorMM2`;
- capacidade em `CorrenteA`;
- fonte dos dados;
- indicador de validade profissional.

### dimensionar_condutor_preliminar

O algoritmo:

1. valida a preparacao recebida;
2. valida a politica;
3. rejeita politica sem tabela parametrizada;
4. rejeita dados demonstrativos sem permissao explicita;
5. filtra linhas compativeis com os criterios de instalacao;
6. seleciona a menor secao cuja capacidade parametrizada atende a corrente;
7. registra o processo no `CalculationLedger`.

A formula registrada e:

`selecionar menor secao com Iz >= Ib`

Onde:

- `Ib` e a corrente do circuito;
- `Iz` e a capacidade parametrizada da linha de condutor.

## Calculation Ledger

Cada selecao registra:

- identificacao do circuito;
- corrente do circuito;
- material;
- tipo de isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- tipo de instalacao;
- capacidade da linha selecionada;
- secao preliminar selecionada;
- fonte dos dados;
- se os dados sao profissionais;
- limitacoes aplicaveis;
- referencia interna;
- justificativa tecnica.

## Hipoteses do MVP

- A corrente usada e a corrente aparente calculada nas fases anteriores.
- A selecao e preliminar e depende inteiramente das linhas da politica
  parametrizada.
- A politica padrao permanece bloqueada ate receber dados oficiais/licenciados.
- Dados demonstrativos sao aceitos apenas quando habilitados explicitamente.
- Nao ha aplicacao de fatores completos de temperatura e agrupamento nesta fase.
- Nao ha verificacao de queda de tensao nesta fase.
- Nao ha coordenacao com disjuntor nesta fase.

## Limitacoes

- A NBR 5410 completa nao esta implementada.
- A selecao padrao esta bloqueada sem tabela oficial parametrizada.
- A etapa nao calcula queda de tensao.
- A etapa nao seleciona disjuntor.
- A etapa nao verifica DR, DPS ou eletrodutos.
- A etapa nao verifica curto-circuito.
- A etapa nao executa verificacao termica completa.
- A etapa nao aplica todos os fatores de correcao normativos.
- A etapa nao substitui revisao tecnica do projetista.

## Testes

Foram adicionados testes para:

- selecao preliminar simples com politica demonstrativa;
- bloqueio da politica padrao sem tabela oficial;
- exigencia de permissao explicita para dados demonstrativos;
- corrente incompativel;
- criterios incompativeis;
- entrada de preparacao invalida;
- criterios invalidos dentro da preparacao;
- ledger gerado corretamente;
- garantia de que disjuntor e queda de tensao nao sao calculados.

## Proxima fase sugerida

Antes de iniciar disjuntores, a recomendacao tecnica e parametrizar os dados
oficiais/licenciados de capacidade de conducao e fatores aplicaveis, mantendo a
mesma estrutura de politica. Depois disso, o projeto pode evoluir para
coordenacao com protecao e, em etapa separada, queda de tensao.
