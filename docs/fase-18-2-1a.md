# Fase 18.2.1a - Simplificacao das confirmacoes do fluxo Git

## Objetivo

Esta fase simplifica as confirmacoes do script `scripts/git-flow.ps1`, mantendo
as protecoes importantes do fluxo Git local. O problema observado no uso real
foi que quatro confirmacoes por fase deixavam o processo cansativo e aumentavam
a chance de o usuario digitar uma resposta depois que o script ja havia
terminado.

## Novo comportamento

`verificar` continua somente leitura e nao pede confirmacao.

`finalizar` passou a pedir uma unica confirmacao, depois de:

- rodar validacoes;
- mostrar status;
- listar arquivos;
- mostrar `git diff --stat`;
- mostrar a mensagem do commit;
- mostrar o resumo do que sera feito.

Se confirmado, o script executa `git add --all`, confere
`git diff --cached --check`, verifica se existe conteudo staged e cria o commit.
Ele nao faz checkout, merge ou push.

`integrar` passou a pedir uma unica confirmacao antes de qualquer troca de
branch. Se confirmado, o script executa:

```powershell
git checkout main
git pull --ff-only origin main
git merge --ff-only <branch-da-fase>
git push origin main
```

Se cancelado, ele nao troca de branch, nao faz pull, nao faz merge e nao faz
push.

## Respostas aceitas

A confirmacao aceita, ignorando maiusculas/minusculas e espacos externos:

- `S`;
- `SIM`;
- `CONFIRMAR`.

Qualquer outra resposta cancela a acao.

## Protecoes preservadas

Continuam proibidos:

- `git reset`;
- `git restore`;
- `git clean`;
- push forcado;
- merge sem `--ff-only`;
- pull sem `--ff-only`;
- rebase automatico;
- stash automatico;
- exclusao automatica de branch;
- commit na `main`;
- `Invoke-Expression`;
- `--no-verify`;
- opcao publica para pular confirmacao ou testes.

Continuam ativos:

- `Set-StrictMode -Version Latest`;
- `$ErrorActionPreference = "Stop"`;
- verificacao de exit code;
- localizacao segura de Git e `uv`;
- validacao completa antes do commit;
- fast-forward obrigatorio na integracao.

## Testes

Os testes continuam usando repositorios temporarios. Eles cobrem:

- `verificar` sem confirmacao e sem alterar repositorio;
- `finalizar` aceitando `S`, `SIM`, `CONFIRMAR`, minusculas e espacos externos;
- `finalizar` cancelando com `N` ou texto desconhecido sem executar `git add`;
- `finalizar` com apenas uma pergunta;
- `integrar` aceitando respostas validas e executando checkout, pull, merge e
  push em origin temporario;
- `integrar` cancelando antes de qualquer troca de branch;
- ausencia de opcoes publicas para pular confirmacao;
- ausencia de operacoes proibidas no script;
- criacao de repositorios temporarios fora do repositorio real.

## Limites da fase

Nao houve alteracao em Streamlit, interface, motor de engenharia, dominio,
aplicacao, JSON, CSV, graficos, memorial, materiais, relatorios, GitHub Actions
ou calculos eletricos.
