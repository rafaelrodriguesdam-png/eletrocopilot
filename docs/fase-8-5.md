# Fase 8.5 - Governanca e Carga de Dados Normativos de Condutores

## Objetivo

Criar uma estrutura segura para carregar, validar e auditar dados
oficiais/licenciados de condutores, usando a parametrizacao criada na Fase 8.

Esta fase nao implementa disjuntores, queda de tensao, DR, DPS, eletrodutos,
PDF, IA, banco de dados, Streamlit ou interface.

## Decisao tecnica

A Fase 8 ja definia as estruturas de parametros de condutores. A Fase 8.5
adiciona governanca sobre esses dados:

- identidade do conjunto de parametros;
- classificacao entre demonstrativo e oficial/licenciado;
- fonte;
- edicao normativa;
- data de parametrizacao;
- responsavel pela parametrizacao;
- criterios suportados;
- validacao de cobertura para os criterios declarados.

Essa separacao e importante porque valores normativos nao devem entrar no
codigo produtivo sem origem controlada e revisao tecnica.

## Estruturas adicionadas

### ConductorParameterDataKind

Classifica o conjunto de parametros como:

- `demonstrativo`;
- `oficial_licenciado`.

### ConductorParameterSetMetadata

Registra os metadados obrigatorios:

- tipo do conjunto;
- fonte;
- edicao normativa;
- data de parametrizacao;
- responsavel pela parametrizacao;
- observacoes opcionais.

Conjunto com dados, mas sem metadados, e rejeitado.

### SupportedConductorCriterion

Declara quais combinacoes a tabela afirma cobrir:

- tipo de circuito;
- material;
- tipo de isolacao;
- metodo de instalacao;
- numero de condutores carregados;
- tipo de instalacao.

### carregar_parametros_condutores

Funcao de carga estruturada que cria um `ConductorSizingParameterSet` e dispara
as validacoes do dominio. Ela nao le arquivos, nao acessa banco e nao embute
dados normativos.

## Validacoes

A estrutura rejeita:

- conjunto parametrizado sem metadados;
- fonte vazia;
- responsavel vazio;
- edicao normativa vazia;
- criterio suportado sem linha correspondente na tabela de capacidade;
- criterio suportado sem secao minima correspondente;
- criterio suportado sem fator de temperatura correspondente;
- criterio suportado sem mapeamento de metodo de instalacao correspondente;
- politica oficial com dados demonstrativos;
- uso profissional quando o conjunto nao e oficial/licenciado, completo e
  marcado como profissional.

## Politica padrao

A politica padrao continua bloqueada:

- nao possui dados oficiais parametrizados;
- nao possui tabela de capacidade;
- nao permite uso profissional;
- nao calcula disjuntores;
- nao calcula queda de tensao.

## Dados demonstrativos

Dados demonstrativos continuam restritos aos testes. Eles precisam:

- estar marcados como `demonstrativo`;
- usar fonte de teste explicita;
- ter registros marcados como nao profissionais;
- exigir `permitir_dados_demonstrativos=True` no motor.

Eles nao representam valores da ABNT NBR 5410.

## Dados oficiais/licenciados

Para uso profissional futuro, o conjunto devera:

- declarar tipo `oficial_licenciado`;
- informar fonte oficial/licenciada;
- informar edicao normativa;
- informar data de parametrizacao;
- informar responsavel pela parametrizacao;
- declarar criterios suportados;
- cobrir todos os criterios declarados;
- conter apenas registros marcados como profissionais;
- passar por revisao tecnica antes de uso.

## Hipoteses

- A governanca valida estrutura e rastreabilidade, nao a correcao tecnica dos
  valores.
- A carga de dados reais sera feita em fase posterior, a partir de fonte
  oficial/licenciada.
- A selecao preliminar existente continua dependente da politica parametrizada.
- A Fase 8.5 nao altera o escopo de calculos eletricos.

## Limitacoes

- Nenhum valor real da NBR 5410 foi inserido.
- A NBR 5410 completa nao esta implementada.
- Nao ha selecao de disjuntor.
- Nao ha queda de tensao.
- Nao ha DR, DPS ou eletrodutos.
- Nao ha banco de dados ou interface de importacao.
- Nao ha declaracao de conformidade profissional.

## Testes

Foram adicionados ou ajustados testes para:

- bloqueio de conjunto demonstrativo em uso profissional;
- permissao de conjunto demonstrativo apenas com flag explicita;
- rejeicao de conjunto oficial sem fonte;
- rejeicao de conjunto oficial incompleto;
- obrigatoriedade de metadados;
- rejeicao de cobertura incompleta para criterios suportados;
- garantia de que disjuntores e queda de tensao continuam fora do escopo.

## Proxima etapa recomendada

O projeto ainda nao deve iniciar disjuntores. Antes disso, e recomendavel fazer
uma fase de carga auditada dos dados oficiais/licenciados de condutores, com
revisao tecnica dos valores e cobertura dos criterios suportados. Depois dessa
auditoria, a coordenacao com protecao pode ser planejada em fase separada.
