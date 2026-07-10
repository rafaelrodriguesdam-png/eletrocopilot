# Fase 8 - Parametrizacao Oficial para Condutores

## Objetivo

Preparar a estrutura para receber dados oficiais/licenciados usados no
dimensionamento de condutores, sem embutir valores normativos sem
rastreabilidade e sem declarar conformidade profissional antes da
parametrizacao completa.

Esta fase nao implementa disjuntores, queda de tensao, DR, DPS, eletrodutos,
PDF, IA, banco de dados, Streamlit, interface, login ou SaaS.

## Revisao da Fase 7

A Fase 7 ja possuia:

- calculo preliminar por menor secao com capacidade parametrizada suficiente;
- resultado com `BitolaCondutorMM2`;
- ledger da selecao;
- politica padrao bloqueada;
- dados demonstrativos restritos a testes.

A lacuna tecnica era que a politica ainda tratava principalmente uma lista de
linhas de capacidade. Para evoluir com seguranca, foi criado um conjunto
estruturado de parametros de condutores.

## Estruturas criadas

### ConductorSizingParameterSet

Agrupa os dados que precisam existir antes de uma selecao profissional:

- secoes normalizadas;
- tabela de capacidade de conducao;
- secoes minimas;
- fatores de temperatura;
- fatores de agrupamento;
- mapeamentos de metodo de instalacao.

O conjunto vazio existe para manter a politica padrao bloqueada.

### ConductorAmpacityRow

Representa uma linha parametrizada de capacidade de conducao com:

- material;
- tipo de isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- tipo de instalacao;
- secao;
- capacidade de corrente;
- fonte dos dados;
- indicador de dados profissionais.

### MinimumConductorSectionRule

Representa uma secao minima declarada por tipo de circuito e material.

### TemperatureCorrectionFactor

Representa um fator de correcao por temperatura, sem aplicar o fator nesta
fase.

### GroupingCorrectionFactor

Representa um fator de correcao por agrupamento, sem aplicar o fator nesta
fase.

### InstallationMethodMapping

Mapeia a categoria interna de metodo de instalacao para uma chave de referencia
da fonte parametrizada. O codigo da referencia precisa vir da fonte
oficial/licenciada usada pelo projeto.

## Decisoes tecnicas

- A modelagem de condutores foi separada em `standards/nbr5410/conductors.py`
  para manter coesao e evitar crescimento excessivo de `residential.py`.
- A politica residencial passou a apontar para `ConductorSizingParameterSet`.
- `linhas_capacidade` permanece como propriedade de compatibilidade, derivada
  da tabela de capacidade do conjunto de parametros.
- A selecao preliminar rejeita parametrizacao incompleta.
- Politica marcada como oficial exige estrutura completa e dados profissionais.
- Politica nao oficial ou demonstrativa exige permissao explicita no motor.

## Politica padrao bloqueada

A politica padrao residencial continua com:

- conjunto de parametros vazio;
- `dados_oficiais_parametrizados = False`;
- limitacoes explicitas.

Assim, o sistema nao seleciona condutores em modo profissional sem dados
oficiais/licenciados completos.

## Dados demonstrativos

Dados demonstrativos existem apenas nos testes. Eles:

- usam fonte `POLITICA_DE_TESTE_NAO_PROFISSIONAL`;
- sao marcados como nao profissionais;
- exigem `permitir_dados_demonstrativos=True`;
- servem apenas para testar fluxo, validacoes, rejeicoes e ledger.

Eles nao representam dados da ABNT NBR 5410 e nao devem ser usados em projeto
real.

## Validacoes adicionadas

A estrutura valida:

- duplicidade de secoes normalizadas;
- secao de tabela fora do catalogo normalizado;
- secao minima fora do catalogo normalizado;
- fatores de temperatura maiores que zero;
- fatores de agrupamento maiores que zero;
- mapeamentos de metodo com codigo de referencia obrigatorio;
- politica oficial incompleta;
- politica oficial com dados nao profissionais;
- parametrizacao incompleta antes da selecao.

## Hipoteses adotadas

- A Fase 8 cria estrutura de parametrizacao, nao insere valores normativos.
- A verificacao de completude estrutural nao substitui auditoria tecnica dos
  dados.
- O indicador `dados_profissionais` depende de processo futuro de carga e
  revisao de dados oficiais/licenciados.
- Fatores de temperatura e agrupamento ainda nao sao aplicados ao calculo.
- Secoes minimas ainda nao alteram a selecao preliminar.

## Limitacoes

- A NBR 5410 completa nao esta implementada.
- Nao ha tabela oficial parametrizada no codigo produtivo.
- Nao ha verificacao de queda de tensao.
- Nao ha selecao de disjuntor.
- Nao ha DR, DPS ou eletrodutos.
- Nao ha verificacao de curto-circuito.
- Nao ha coordenacao completa entre condutor e protecao.
- Nao ha relatorio profissional de conformidade.

## Dados oficiais ainda necessarios

Antes de uso profissional, devem ser parametrizados e revisados a partir de
fonte oficial/licenciada:

- tabelas de capacidade de conducao;
- secoes normalizadas aplicaveis;
- secoes minimas por circuito/material;
- fatores de temperatura;
- fatores de agrupamento;
- mapeamento dos metodos de instalacao;
- criterios por material, isolacao e numero de condutores carregados;
- escopo exato da edicao normativa adotada.

## Testes

Foram adicionados ou ajustados testes para:

- politica padrao sem dados oficiais bloqueada;
- politica demonstrativa exigindo permissao explicita;
- parametrizacao incompleta rejeitada;
- criterios sem correspondencia rejeitados;
- secoes duplicadas rejeitadas;
- secoes fora do catalogo rejeitadas;
- fatores invalidos rejeitados;
- politica oficial incompleta rejeitada;
- garantia de que disjuntores e queda de tensao continuam fora do escopo.

## Proxima fase sugerida

O proximo passo tecnico recomendado e definir o processo de carga/auditoria dos
dados oficiais/licenciados de condutores. Somente depois disso faz sentido
evoluir para coordenacao com disjuntores. Queda de tensao deve permanecer uma
fase separada.
