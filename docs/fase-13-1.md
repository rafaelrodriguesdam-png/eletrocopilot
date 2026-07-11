# Fase 13.1 - Revisao Pre-Push para GitHub Privado

## Objetivo

Revisar o repositorio antes do primeiro push para GitHub privado, garantindo que
nada sensivel, privado, temporario ou indevido seja enviado.

Esta fase nao cria remoto, nao executa push e nao publica o projeto online.

## Revisoes realizadas

- Branch atual conferida.
- Ultimo commit conferido.
- Working tree conferido no inicio da fase.
- `.gitignore` revisado.
- `.gitattributes` revisado.
- Arquivos rastreados auditados com `git ls-files`.
- Itens sensiveis conferidos com busca por padroes.
- Itens ignorados conferidos com `git check-ignore`.

## Resultado da auditoria

Nao foram encontrados arquivos proibidos rastreados, incluindo:

- PDFs da NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- tokens;
- senhas;
- chaves;
- `.venv/`;
- `work/`;
- `site/`;
- caches;
- `.agents/`.

Os itens criticos continuam ignorados pelo `.gitignore`.

## Documentacao criada

- `docs/pre-push-github.md`;
- `docs/fase-13-1.md`.

## Recomendacao de branch principal

O repositorio local possui `master` e branches de fase.

Para um repositorio novo no GitHub, a recomendacao tecnica e usar `main` como
branch principal, porque esse e o padrao atual da plataforma e reduz atrito para
colaboradores futuros.

No entanto, nenhuma branch deve ser renomeada automaticamente nesta fase. A
decisao deve ser aprovada antes do primeiro push.

## Fora do escopo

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

- `git remote add`;
- `git push`;
- criacao de repositorio remoto;
- deploy;
- publicacao online.

## Proxima recomendacao

Apos o commit desta fase, a proxima etapa deve ser uma fase separada para criar
o repositorio privado e configurar o remoto, somente com aprovacao explicita.

