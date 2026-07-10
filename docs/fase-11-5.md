# Fase 11.5 - Pacote Consolidado de Relatorios

## Objetivo

Criar uma estrutura unica de saida preliminar reunindo o memorial de calculo
inicial e a lista de materiais inicial, sem gerar PDF e sem executar novos
calculos de engenharia.

Esta fase nao implementa PDF, interface Streamlit, IA, banco de dados,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica, novas regras normativas ou selecao final de cabos.

## Decisao arquitetural

A estrutura consolidada foi criada em `engineering/reports/`.

Essa camada foi escolhida porque o pacote nao pertence ao dominio eletrico puro
e tambem nao e renderizacao. Ele apenas compoe resultados estruturados ja
existentes:

- memorial de calculo inicial;
- lista de materiais inicial;
- metadados normativos;
- versao da politica interna;
- avisos de responsabilidade;
- limitacoes do MVP;
- referencias internas;
- status de bloqueios.

A renderizacao Markdown consolidada fica em `infrastructure/reports/`, junto
das outras renderizacoes textuais.

## Data e hora de geracao

O pacote aceita `gerado_em` como valor opcional injetado pela camada chamadora.

Nao ha uso automatico do relogio do sistema. Essa decisao mantem o pacote
deterministico e testavel. Quando a data/hora nao for informada, a renderizacao
mostra `nao informado`.

## Entradas

O pacote consolidado recebe:

- `InitialCalculationMemorial`;
- `InitialMaterialList`;
- data/hora opcional de geracao.

Antes de montar o pacote, a implementacao valida que memorial e lista pertencem
ao mesmo projeto e que os bloqueios de condutores sao consistentes.

## Saida estruturada

`InitialReportPackage` contem:

- projeto;
- memorial de calculo;
- lista de materiais;
- norma base;
- versao da politica interna;
- avisos de responsabilidade;
- limitacoes do MVP;
- referencias internas;
- status de bloqueios;
- data/hora opcional de geracao.

## Renderizacao Markdown

A funcao `renderizar_pacote_relatorios_markdown` gera texto Markdown em memoria.
Ela reutiliza as renderizacoes existentes do memorial e da lista de materiais,
sem reexecutar calculos e sem gerar arquivo.

Os titulos dos relatorios embutidos sao rebaixados para manter o pacote como
documento principal.

## Limitacoes

- O pacote consolidado e preliminar.
- Nao substitui validacao profissional.
- Nao representa relatorio executivo definitivo.
- A NBR 5410 completa nao esta implementada.
- Condutores seguem bloqueados sem dados oficiais/licenciados.
- Disjuntores e queda de tensao nao foram implementados.
- DR, DPS, eletrodutos, diagrama unifilar e planta eletrica nao foram
  implementados.
- PDF, IA, banco e interface nao foram implementados.
- Selecao final de cabos permanece pendente.

## Testes

Foram adicionados testes para:

- criacao do pacote com memorial e lista de materiais;
- presenca da norma base;
- presenca da versao da politica interna;
- presenca de avisos e limitacoes;
- presenca de referencias internas;
- presenca de status de bloqueios;
- renderizacao Markdown consolidada;
- garantia de que PDF, IA, banco, interface, disjuntores, queda de tensao e
  cabos finais nao foram implementados.

## Proxima etapa recomendada

A proxima etapa pode ser uma revisao de contrato do pacote consolidado ou uma
fase tecnica futura de protecoes. PDF e interface devem permanecer separados e
so devem consumir estruturas prontas, sem executar calculos de engenharia.
