# Fase 13 - Preparacao para GitHub Privado

## Objetivo

Preparar o EletroCopilot para backup privado e colaboracao futura no GitHub,
mantendo o MVP Local Academico v0.1 como marco estavel.

Esta fase e de governanca do repositorio. Ela nao cria funcionalidade nova e
nao publica o projeto online.

## Revisao realizada

- Conferencia do `.gitignore`.
- Confirmacao de que `.agents/`, `.venv/`, `work/`, caches e `site/` estao
  ignorados.
- Auditoria de arquivos rastreados com `git ls-files`.
- Confirmacao de que PDFs da NBR 5410, normas privadas, `.env`, chaves, tokens e
  senhas nao estao versionados.
- Criacao de `.gitattributes` para normalizar finais de linha.
- Criacao de documentacao sobre GitHub privado e preparacao do repositorio.

## Documentos criados

- `docs/github-privado.md`;
- `docs/preparacao-repositorio.md`;
- `docs/fase-13.md`.

## Historia oficial do repositorio

Os documentos reforcam que:

- Git controla historico local;
- GitHub privado guarda codigo e documentacao;
- GitHub privado nao e site online;
- `127.0.0.1` funciona apenas no computador que executa o Streamlit;
- outras pessoas precisam clonar o repositorio e rodar localmente;
- deploy online e fase futura;
- normas privadas/licenciadas e PDFs da norma nao devem ser versionados;
- chaves, tokens, `.env` e dados sensiveis nao devem entrar no Git.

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

## Proxima recomendacao

Apos o commit desta fase, o projeto estara pronto para criacao futura de um
repositorio privado no GitHub. O push deve ser feito apenas apos aprovacao
explicita e revisao final dos arquivos rastreados.

