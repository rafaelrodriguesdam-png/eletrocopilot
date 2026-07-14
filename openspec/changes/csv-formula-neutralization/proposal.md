# Proposal

## Problem

APPSEC-001 confirmou que as exportacoes CSV do EletroCopilot podem escrever
celulas textuais iniciadas por prefixos interpretados como formulas em
aplicativos de planilha.

## Motivation

A beta privada permite que testadores exportem CSVs. Mesmo com dados ficticios,
abrir uma planilha com celulas iniciadas por `=`, `+`, `-`, `@`, tabulacao,
retorno de carro ou quebra de linha pode levar o aplicativo de planilha a
interpretar o conteudo como formula.

## Expected Result

Todas as exportacoes CSV passam a neutralizar celulas textuais perigosas antes
de chamar `csv.writer`, sem alterar calculos, colunas, ordem dos dados ou
semantica dos resultados ja calculados.

## Scope

- In scope: neutralizacao centralizada de celulas textuais perigosas em CSV.
- In scope: testes de regressao da politica central.
- In scope: testes das exportacoes reais de quadro de cargas, circuitos e
  materiais preliminares.
- In scope: documentacao da Fase 22B.1.

## Out of Scope

- Out of scope: limites de JSON.
- Out of scope: sanitizacao de Markdown.
- Out of scope: tratamento de excecoes.
- Out of scope: scanner de dependencias.
- Out of scope: alteracoes de interface.
- Out of scope: alteracoes no motor de engenharia ou nos calculos.

## Risks

- Risk: alguns aplicativos de planilha podem exibir o apostrofo literal.
- Risk: aplicar a politica em pontos individuais poderia deixar exportadores
  desprotegidos.
- Risk: converter numeros reais em string para neutralizacao poderia alterar o
  comportamento esperado do `csv.writer`.

## Required Approval

Aprovacao humana e necessaria antes de commit, merge ou push.
