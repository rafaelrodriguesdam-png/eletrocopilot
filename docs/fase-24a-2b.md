# Fase 24A-2B — JSON 1.1 e migração dirigida

## Objetivo

Evoluir o arquivo local para JSON `1.1` sem quebrar arquivos históricos `1.0` e
sem inferir dados elétricos ausentes.

## Implementado

- versão corrente `1.1`;
- suporte de origem a `1.0` e `1.1`;
- migração dirigida `1.0 → 1.1`;
- validação da versão de origem antes da migração;
- persistência opcional de `sistema_alimentacao`;
- preservação do sistema importado no `session_state`;
- schema público Draft 2020-12 para `1.1`;
- congelamento verificável do schema histórico `1.0`;
- exemplos públicos e testes de regressão.

A migração apenas altera `schema_version`. Ela não cria fases, neutro, tensões
nem origem dos dados.

## Fora do escopo

A fase não cria controles visuais de alimentação, ligação de circuitos,
seleção/balanceamento de fases, corrente conforme ligação, proteções, condutores
ou queda de tensão. A integração visual permanece para a Fase 24A-3.
