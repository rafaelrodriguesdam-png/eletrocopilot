# Fase 22C.3 - Hardening e reprodutibilidade do CI

## Objetivo

Reduzir variacao silenciosa no GitHub Actions sem alterar o comportamento do produto.
A fase fixa as referencias das Actions e a versao do uv em um baseline remoto
que ja havia passado integralmente.

Esta fase melhora determinismo, auditabilidade e governanca do CI.
Ela nao afirma reproducibilidade total do ambiente remoto.

## Origem do achado

O Radar tecnico de 09/08/2026 identificou dois pontos relacionados:

- o setup-uv podia selecionar uma versao do uv sem controle explicito;
- as Actions eram referenciadas por major tags moveis.

Os dois pontos foram consolidados em um unico item de hardening do CI.
Nao havia vulnerabilidade comprovada nas Actions e o achado nao bloqueou a Fase 24B-2.

## Baseline comprovado

A mudanca usa como referencia o CI #69 do PR #20, concluido com sucesso.

O run utilizou:

- actions/checkout: 11d5960a326750d5838078e36cf38b85af677262;
- actions/setup-python: a26af69be951a213d495a4c3e4e4022e16d87065;
- astral-sh/setup-uv: d4b2f3b6ecc6e67c4457f6d3e41ec42d3d0fcb86;
- uv 0.12.3.

O mesmo run aprovou smoke import do Streamlit, Black, Ruff, MyPy,
1079 testes e MkDocs strict.

A Fase 22C.3 congela esse baseline em vez de atualizar simultaneamente as ferramentas.

## Alteracoes

- pinagem das tres Actions por SHA completo;
- declaracao explicita de uv 0.12.3;
- verificacao fail-fast da versao efetivamente instalada do uv.

A verificacao ocorre antes da sincronizacao das dependencias e dos gates de qualidade.

## Politica de atualizacao

As referencias pinadas e a versao do uv nao devem ser atualizadas silenciosamente.

Uma atualizacao futura deve identificar deliberadamente a nova versao ou SHA,
revisar a origem da Action, executar os gates, validar o CI remoto e registrar
a alteracao em Pull Request.

Os comentarios junto aos SHAs preservam a major tag como referencia humana,
mas a execucao depende exclusivamente do SHA completo.

## Fora do escopo

- codigo de produto;
- engenharia eletrica;
- regras normativas;
- Streamlit;
- JSON e schemas;
- dependencias Python;
- uv.lock;
- calculos, protecoes ou balanceamento;
- Fase 24B-3;
- atualizacao das Actions para novas major versions.

## Riscos residuais

ubuntu-latest continua sendo uma referencia movel e python-version 3.13 permite
variacao da versao patch do CPython. Portanto, esta fase nao torna o CI
totalmente reproduzivel.

O CI #69 tambem registrou aviso de depreciacao do Node.js 20 nas tres Actions.
A modernizacao das major versions permanece como trabalho futuro separado.

## Criterio de encerramento

- tres Actions pinadas por SHA completo;
- uv 0.12.3 declarado explicitamente;
- versao efetiva do uv verificada pelo workflow;
- gates locais verdes;
- CI remoto do PR aprovado;
- logs remotos confirmando uv 0.12.3.

Dois runs com essa configuracao devem utilizar a mesma versao declarada do uv,
salvo atualizacao deliberada e revisada.

## Primeira validacao remota

O CI #71 confirmou que as tres Actions foram carregadas pelos SHAs pinados
e que o setup-uv instalou corretamente uv 0.12.3.

A execucao falhou somente na primeira verificacao literal baseada em
uv --version. A verificacao foi refinada para usar uv self version --short,
comparando apenas o numero da versao e registrando o valor observado no log.

Essa falha nao indicou desvio da versao pinada nem falha das Actions.
