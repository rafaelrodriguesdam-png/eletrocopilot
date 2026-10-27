# Proposta — Fase 22C.4: dependências sem uso atual

## Problema e motivação

A main `a95184e685c529ecaa4607f03cf6fa54ed7cd1fc` declara matplotlib,
reportlab e sqlalchemy como dependências de produção. A conferência dos 531
blobs da cópia local contra essa main não encontrou divergências.
A análise AST de imports em src, tests, scripts e experiments não encontrou
imports desses três módulos. A busca textual encontrou nomes em testes de
fronteira/ausência de integração, sem uso das bibliotecas. Os gráficos atuais
usam st.bar_chart. A auditoria histórica 22C.1 já havia registrado os candidatos.

## Resultado esperado e escopo

Remover somente os três requisitos diretos sem uso atual e regenerar o uv.lock.
Validar em ambiente novo, sem instalações residuais dessas bibliotecas.
Documentar a decisão na fase e no roteiro, preservando documentos históricos.

## Fora do escopo

Atualizar versões dos pacotes mantidos, implementar PDF/banco/gráficos novos,
alterar cálculos, JSON, CI, interface ou dependências de desenvolvimento.
Não é uma auditoria atual de vulnerabilidades e não afirma economia medida.

## Riscos

Uso dinâmico não detectado pela análise estática e remoção de pacotes compartilhados.
A instalação limpa e a suíte completa devem verificar o comportamento real.

## Aprovação necessária

Aprovação humana deste contrato antes da alteração de pyproject.toml ou uv.lock.
Publicação e integração continuam sujeitas às autorizações específicas do AGENTS.md.
