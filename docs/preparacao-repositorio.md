# Preparacao do Repositorio

> **Documento histórico:** este guia registra a preparação e a publicação
> inicial quando o repositório ainda era privado. O estado atual é descrito em
> `baseline-mvp-pos-fase-23j.md`.


## Objetivo

Este documento descreve a verificacao minima antes de enviar o EletroCopilot
para um repositorio privado no GitHub.

O objetivo e proteger dados sensiveis, reduzir ruido de ambiente local e manter
o repositorio limpo para backup e colaboracao futura.

## Arquivos que podem ser versionados

- Codigo-fonte em `src/`.
- Testes em `tests/`.
- Documentacao em `docs/`.
- Configuracoes de qualidade como `pyproject.toml`.
- `uv.lock`.
- README, LICENSE, `.editorconfig`, `.gitignore` e `.gitattributes`.
- Snapshots e arquivos golden dos testes.

## Arquivos que nao devem ser versionados

- `.venv/`;
- `work/`;
- `.agents/`;
- `site/`;
- `__pycache__/`;
- `.pytest_cache/`;
- `.mypy_cache/`;
- `.ruff_cache/`;
- arquivos `.env`;
- senhas, tokens e chaves;
- bancos locais;
- logs;
- arquivos temporarios;
- PDFs da norma;
- pastas de normas privadas/licenciadas.

## Normas privadas e PDFs

Documentos oficiais/licenciados da ABNT NBR 5410 nao devem entrar no
repositorio.

Se for necessario manter uma copia local para consulta, usar uma pasta ignorada,
por exemplo:

```text
normas_privadas/
```

O codigo deve registrar apenas metadados, referencias compactas, hipoteses e
limitacoes. Tabelas completas ou textos extensos da norma nao devem ser
copiados.

## Verificacoes recomendadas

Antes de cada commit relevante:

```powershell
git status
git diff --check
uv run black .
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run mkdocs build --strict
```

Para procurar arquivos rastreados indevidos:

```powershell
git ls-files
```

Revisar especialmente nomes contendo:

- `.env`;
- `.pdf`;
- `secret`;
- `token`;
- `senha`;
- `password`;
- `.pem`;
- `.key`;
- `.p12`;
- `normas_privadas`;
- `normas_licenciadas`.

## Arquivos ignorados relevantes

O `.gitignore` deve continuar ignorando:

- `.agents/`;
- `.venv/`;
- `work/`;
- `site/`;
- caches;
- logs;
- arquivos temporarios;
- normas privadas/licenciadas;
- segredos e credenciais locais.

## Final de linha

O arquivo `.gitattributes` normaliza arquivos de texto para LF. Isso reduz
avisos de CRLF/LF no Windows e torna o historico mais consistente entre
maquinas.

## O que esta fase nao faz

Esta preparacao nao cria repositorio remoto, nao executa push e nao publica o
sistema.

Tambem nao implementa PDF, IA, banco, login, deploy online, disjuntores, queda
de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta eletrica ou selecao
final de cabos.
