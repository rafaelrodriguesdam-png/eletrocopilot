# Proposal

## Problem

A importacao JSON local aceita arquivos sem limites operacionais explicitos de
tamanho, profundidade, quantidade de ambientes, quantidade de cargas e tamanho de
texto. Na beta privada, isso pode prejudicar memoria, CPU e UX, alem de dificultar
mensagens controladas para usuarios.

## Motivation

O relatorio AppSec somente leitura registrou o APPSEC-002 como risco potencial.
Antes de ampliar a beta, a importacao precisa rejeitar entradas excessivas de
forma deterministica, amigavel e atomica, sem alterar motor de engenharia,
calculos eletricos ou schema publico do JSON.

## Expected Result

O importador JSON deve aplicar limites operacionais da beta antes de atualizar o
estado da interface. Arquivos invalidos ou acima dos limites devem ser rejeitados
com mensagem clara, sem traceback, sem aplicacao parcial e sem apagar resultados
existentes.

## Scope

- In scope:
  - limite de upload JSON em bytes;
  - limite de ambientes importados;
  - limite de cargas especificas/TUE por ambiente;
  - limite total de cargas especificas/TUE persistidas;
  - limite de caracteres em textos importados;
  - limite de profundidade apos parse JSON;
  - testes unitarios e AppTest focados em importacao JSON;
  - documentacao da fase.

## Out of Scope

- Out of scope:
  - limites tecnicos de instalacao eletrica;
  - novas regras da NBR 5410;
  - CSV, Markdown, PDF, IA, banco, autenticacao, deploy ou infraestrutura;
  - alteracao do schema version `1.0`.

## Risks

- Risk: endurecer o contrato pode rejeitar arquivos manuais antes aceitos.
  - Mitigacao: preservar o JSON exportado pelo proprio sistema e documentar os
    limites como operacionais da beta.
- Risk: payloads extremamente profundos podem falhar no parser padrao antes da
  validacao de profundidade.
  - Mitigacao: aplicar limite de bytes antes do parse e converter `RecursionError`
    em erro controlado.

## Required Approval

Aprovacao humana do Tech Lead antes de commit, merge ou push.
