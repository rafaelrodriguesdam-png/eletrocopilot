# Fase 11 - Lista de Materiais Inicial

## Objetivo

Criar uma lista de materiais inicial e preliminar, baseada apenas nos dados que
o sistema ja calcula com seguranca.

Esta fase nao implementa PDF, interface Streamlit, IA, banco de dados,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica, novas regras normativas ou selecao final de cabos.

## Decisao arquitetural

A lista estruturada foi criada em `engineering/materials/initial.py`.

A renderizacao Markdown foi criada em `infrastructure/reports/materials_markdown.py`.

Essa separacao mantem o motor responsavel por organizar dados estruturados e
mantem a apresentacao textual em infraestrutura. A lista pode alimentar uma
futura interface ou relatorio sem mover regras de engenharia para a camada de
apresentacao.

## Entradas

A lista consome resultados ja produzidos por fases anteriores:

- projeto;
- ambientes;
- cargas declaradas;
- previsao de carga;
- divisao logica de circuitos;
- correntes por circuito;
- status de dimensionamento de condutores bloqueado.

## Saidas

A estrutura `InitialMaterialList` contem:

- aviso preliminar;
- itens preliminares;
- observacoes sobre condutores bloqueados;
- itens pendentes;
- limitacoes do MVP.

Os itens preliminares cobrem:

- pontos logicos preliminares de iluminacao;
- pontos minimos de TUG;
- cargas especificas e TUE declaradas;
- circuitos sugeridos.

## Pontos de iluminacao

O motor atual calcula potencia minima de iluminacao por ambiente, mas ainda nao
calcula quantidade fisica de luminarias, comandos, interruptores ou pontos
posicionados em planta.

Por isso, a lista usa um "ponto logico preliminar de iluminacao" por ambiente
com previsao de iluminacao. Esse item e um marcador de levantamento inicial, nao
uma especificacao final de luminarias.

## Itens pendentes

A lista registra como pendentes, e nao como materiais finais:

- cabos com bitola final;
- disjuntores definitivos;
- DR;
- DPS;
- eletrodutos;
- quadro de distribuicao dimensionado;
- dispositivos de protecao complementares.

Esses itens dependem de fases futuras de dimensionamento, coordenacao,
roteamento, protecao e validacao profissional.

## Limitacoes

- A lista nao substitui levantamento final em campo ou projeto executivo.
- A lista nao representa lista de compra definitiva.
- A NBR 5410 completa nao esta implementada.
- Condutores continuam bloqueados sem parametrizacao oficial/licenciada.
- Cabos finais, protecoes e eletrodutos nao sao selecionados nesta fase.
- PDF, IA, banco de dados e interface nao sao implementados nesta fase.

## Testes

Foram adicionados testes para:

- geracao de lista com projeto simples;
- contagem de pontos logicos de iluminacao;
- contagem de pontos de TUG;
- inclusao de TUE e cargas especificas;
- inclusao de circuitos sugeridos;
- registro de bloqueio de condutores;
- presenca de limitacoes e itens pendentes;
- garantia de que itens dependentes nao entram como materiais finais;
- renderizacao Markdown da lista;
- garantia de que PDF, IA, banco, interface, disjuntores, queda de tensao e
  cabos finais nao foram implementados.

## Proxima etapa recomendada

A proxima etapa pode preparar um contrato de relatorio consolidado, combinando
memorial e lista de materiais em estruturas separadas, ou retomar uma fase
tecnica futura para protecoes. PDF, interface e selecao final de cabos devem
continuar bloqueados ate aprovacao explicita.
