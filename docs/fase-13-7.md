# Fase 13.7 - Protecao da Main e Fluxo de Pull Request

## Objetivo

Documentar o fluxo seguro para proteger a branch `main` e usar Pull Requests no
repositorio privado do EletroCopilot.

Esta fase prepara o processo de revisao, mas nao altera configuracoes remotas
do GitHub automaticamente.

## Arquivos criados

- `docs/protecao-main-pr.md`;
- `docs/fase-13-7.md`.

## Responsabilidades da fase

Esta fase registra:

- o que e a branch `main`;
- por que a `main` deve representar a versao estavel;
- por que nao se deve trabalhar direto na `main`;
- o que e Pull Request;
- quando abrir Pull Request;
- como revisar, aprovar, rejeitar e mergear mudancas;
- checklist antes de merge;
- classificacao de mudancas por nivel de risco;
- recomendacoes futuras de branch protection no GitHub;
- orientacao para colaboradores leigos;
- cuidado especial com mudancas criticas.

## Fluxo de Pull Request definido

O fluxo recomendado e:

1. Atualizar a `main` local.
2. Criar branch de fase ou tarefa.
3. Implementar mudanca pequena.
4. Rodar validacoes.
5. Fazer commit claro.
6. Abrir Pull Request no GitHub.
7. Revisar diff.
8. Conferir arquivos sensiveis.
9. Conferir escopo proibido.
10. Mergear somente depois de revisao.
11. Apagar branch se fizer sentido.

## Checklist de merge

O checklist criado exige:

- `git status` limpo;
- `uv run black .`;
- `uv run ruff check .`;
- `uv run mypy src tests`;
- `uv run pytest`;
- `uv run mkdocs build --strict`;
- `git diff --check`;
- ausencia de PDF da NBR 5410;
- ausencia de normas privadas/licenciadas;
- ausencia de `.env`, senha, token, chave ou arquivo pessoal;
- ausencia de `.venv/`, `work/`, `site/`, caches ou logs;
- documentacao atualizada quando necessario;
- escopo da fase respeitado.

## Classificacao de mudancas

As mudancas foram classificadas em:

- documentacao simples;
- interface;
- testes;
- motor de engenharia;
- regras normativas;
- seguranca;
- GitHub/infraestrutura.

Mudancas em motor, calculos, normas, seguranca ou dados oficiais/licenciados
exigem revisao mais rigorosa e fase propria.

## Protecao da main

A documentacao recomenda configurar protecao da `main` futuramente pelo proprio
GitHub, em `Settings`, `Branches` ou `Rulesets`.

Recomendacoes futuras:

- exigir Pull Request antes de merge;
- exigir branch atualizada antes de merge, se possivel;
- exigir revisao quando houver colaboradores;
- bloquear push direto na `main`, se a configuracao estiver disponivel.

Nenhuma dessas configuracoes foi aplicada automaticamente nesta fase.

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
- configuracao automatica de branch protection;
- configuracao de GitHub Actions;
- publicacao de release;
- push automatico.

## Proxima recomendacao

A proxima etapa recomendada e uma fase curta de triagem e priorizacao de issues
futuras, ainda sem adicionar colaboradores, configurar automacoes ou alterar o
motor de engenharia.

