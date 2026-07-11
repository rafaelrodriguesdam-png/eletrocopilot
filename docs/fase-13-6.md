# Fase 13.6 - Templates de Issues e Pull Requests

## Objetivo

Criar templates do GitHub para padronizar bugs, sugestoes, mudancas de
documentacao e Pull Requests no repositorio privado do EletroCopilot.

Esta fase nao adiciona colaboradores, nao configura deploy e nao executa push
automatico.

## Arquivos criados

- `.github/ISSUE_TEMPLATE/bug_report.md`;
- `.github/ISSUE_TEMPLATE/feature_request.md`;
- `.github/ISSUE_TEMPLATE/documentation.md`;
- `.github/ISSUE_TEMPLATE/config.yml`;
- `.github/pull_request_template.md`;
- `docs/templates-github.md`;
- `docs/fase-13-6.md`.

## Decisoes registradas

- Issues em branco foram desabilitadas.
- Bugs devem informar passos para reproduzir.
- Sugestoes devem explicar impacto e se precisam de fase propria.
- Mudancas de documentacao devem indicar publico-alvo.
- Pull Requests devem declarar testes, escopo e checklist de seguranca.
- Nada sensivel deve ser anexado ou versionado.
- Mudancas devem ser pequenas e revisaveis.

## Reforcos de escopo

Os templates reforcam que:

- GitHub privado nao e site online;
- a interface roda localmente;
- PDF, IA, banco, login, deploy, disjuntores, queda de tensao, DR, DPS,
  eletrodutos e cabos finais nao devem ser implementados sem fase aprovada;
- alteracoes em motor, calculo ou norma exigem justificativa e testes.

## Escopo preservado

Esta fase nao implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticacao ou SaaS;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas;
- novas funcionalidades de interface.

Tambem nao executa:

- adicao de colaboradores;
- alteracao de permissoes no GitHub;
- configuracao de deploy;
- publicacao de release;
- push automatico.

## Proxima recomendacao

A proxima etapa pode ser uma fase de protecao operacional da `main`, ainda sem
alterar configuracoes remotas automaticamente, ou uma fase tecnica futura
aprovada separadamente.

