# Proposal

## Problem

A interface Streamlit possuia pelo menos um caminho confirmado de exposicao de
detalhes tecnicos de excecao inesperada. Exibir `str(exc)`, tipo da excecao,
traceback, caminhos locais ou conteudo de entrada pode vazar informacao sensivel
durante a beta privada.

## Motivation

O relatorio AppSec registrou o APPSEC-004 como melhoria defensiva necessaria
antes de ampliar o uso da beta. A interface deve comunicar falhas inesperadas de
forma segura e preservar o estado atual do usuario, sem esconder validacoes
esperadas e controladas.

## Expected Result

Falhas inesperadas em acoes de interface exibem apenas mensagens seguras,
padronizadas e em portugues. O log interno registra somente mensagem fixa,
identificador estavel de operacao e o marcador `details_suppressed=true`.
Traceback, tipo da excecao, mensagem original, caminhos, tokens e dados do
usuario sao deliberadamente suprimidos. Validacoes esperadas permanecem
especificas.

## Scope

- In scope:
  - politica central de apresentacao segura de erros inesperados;
  - protecao de geracao de resultados;
  - protecao de importacao e exportacao JSON;
  - protecao de exportacao CSV;
  - protecao de renderizacao Markdown no Streamlit;
  - testes com excecoes sentinela contendo dados sensiveis;
  - documentacao da fase.

## Out of Scope

- Out of scope:
  - auditoria de dependencias;
  - telemetry, Sentry ou monitoramento remoto;
  - alteracao do motor de engenharia;
  - novas regras normativas;
  - PDF, IA, banco, login, deploy ou infraestrutura;
  - tratamento global de excecoes do Streamlit.

## Risks

- Risk: tornar erros esperados genericos demais.
  - Mitigacao: manter `StreamlitInputValidationError` fora da politica de erros
    inesperados.
- Risk: esconder falhas de desenvolvimento.
  - Mitigacao: registrar log interno com mensagem fixa, identificador de
    operacao e `details_suppressed=true`.
- Risk: renderizar downloads parciais.
  - Mitigacao: preparar todos os CSVs antes de renderizar qualquer botao.

## Required Approval

Aprovacao humana do Tech Lead antes de commit, merge ou push.
