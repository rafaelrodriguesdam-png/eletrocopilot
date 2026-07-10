# Fase 11.6 - Snapshot e Regressao do Relatorio Consolidado

## Objetivo

Criar um snapshot de regressao para o Markdown consolidado do pacote de
relatorios, protegendo o contrato textual contra mudancas acidentais em fases
futuras.

Esta fase nao implementa PDF, interface Streamlit, IA, banco de dados,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica, novas regras normativas ou selecao final de cabos.

## Estrategia adotada

A estrategia usa um arquivo golden versionado em
`tests/snapshots/consolidated_report_simple.md`.

O teste de integracao monta um projeto residencial simples, gera memorial,
lista de materiais e pacote consolidado, renderiza o Markdown consolidado e
compara a string completa com o snapshot esperado.

Nao foi adicionada dependencia externa de snapshot testing. O arquivo e
Markdown legivel, versionavel e revisavel por diff.

## Cenario do snapshot

O snapshot usa:

- projeto residencial simples;
- sala;
- cozinha;
- uma carga TUE declarada;
- previsao de carga;
- divisao logica de circuitos;
- corrente por circuito;
- condutores bloqueados sem dados oficiais/licenciados;
- data/hora fixa e injetada para manter determinismo.

## O que o snapshot protege

O snapshot verifica que o relatorio consolidado contem:

- memorial de calculo inicial;
- lista de materiais inicial;
- norma base;
- versao da politica interna;
- avisos de responsabilidade;
- limitacoes do MVP;
- referencias internas;
- status de bloqueios;
- registros e secoes essenciais herdadas dos relatorios embutidos.

## Garantias contra afirmacoes indevidas

Os testes verificam que o snapshot nao afirma:

- conformidade completa com a NBR 5410;
- PDF implementado;
- IA implementada como executor de calculos;
- banco de dados ou interface implementados;
- disjuntores implementados;
- queda de tensao implementada;
- DR, DPS ou eletrodutos implementados;
- selecao final de cabos implementada.

## Como atualizar o snapshot

O snapshot deve ser atualizado somente quando a mudanca textual for intencional.

Procedimento recomendado:

1. Alterar a estrutura ou renderizacao do pacote consolidado.
2. Rodar os testes e confirmar que a falha de snapshot representa a mudanca
   esperada.
3. Atualizar o arquivo golden de forma explicita.
4. Revisar o diff completo de `tests/snapshots/consolidated_report_simple.md`.
5. Confirmar que avisos, limitacoes e bloqueios continuam presentes.
6. Confirmar que o texto nao passou a declarar funcionalidades ainda nao
   implementadas.
7. Rodar a validacao completa antes do commit.

Atualizar snapshot apenas para "fazer o teste passar" e uma pratica proibida
neste projeto.

## O que o snapshot nao substitui

O snapshot nao substitui:

- testes unitarios dos algoritmos deterministicos;
- testes de integracao do fluxo de engenharia;
- validacao profissional do projeto eletrico;
- auditoria de parametros normativos oficiais/licenciados;
- revisao tecnica das decisoes de arquitetura.

Ele protege a forma textual consolidada, nao a corretude normativa completa.

## Proxima etapa recomendada

A proxima etapa pode revisar contratos de saida para futura exportacao, ainda
sem PDF, ou retomar uma fase tecnica futura de protecoes. PDF, interface,
disjuntores, queda de tensao e selecao final de cabos devem permanecer
bloqueados ate aprovacao explicita.
