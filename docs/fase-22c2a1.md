# Fase 22C.2a.1 - Correcao controlada dos achados do Black

## Objetivo

Corrigir exclusivamente o achado `DEP-001` da Fase 22C.1, atualizando Black de
`25.12.0` para `26.3.1`.

A versao `26.3.1` foi escolhida por ser a menor versao registrada na auditoria
que cobre os dois achados conhecidos atribuidos ao Black:

| Identificador | Aliases | Versao corrigida |
| --- | --- | --- |
| PYSEC-2026-2121 | CVE-2026-32274, GHSA-3936-cmfr-pm3m | 26.3.1 |
| PYSEC-2026-2120 | CVE-2026-31900, GHSA-v53h-f6m7-xcgm | 26.3.0 |

Esta fase nao atualiza Pytest, nao cria `SECURITY.md`, nao altera codigo de
produto, testes, CI, Streamlit, calculos, dominio, JSON, CSV, relatorios
Markdown do produto ou regras normativas.

## Escopo

Escopo permitido:

- alterar a dependencia direta do Black em `pyproject.toml`;
- atualizar o `uv.lock` de forma direcionada para Black `26.3.1`;
- sincronizar o ambiente a partir do lockfile;
- executar a baseline antes e depois;
- executar nova auditoria com `pip-audit`;
- documentar evidencias.

Fora do escopo:

- atualizar Pytest;
- atualizar outras dependencias;
- executar Black em modo de formatacao;
- corrigir codigo, testes ou configuracao;
- criar `SECURITY.md`;
- fazer Git de escrita, commit, push, merge, integracao ou deploy.

## Estado inicial

| Item | Valor |
| --- | --- |
| Branch | `fase-22c2a1-atualizar-black` |
| Git status inicial | limpo |
| `uv` | `uv 0.11.28` |
| Python local via `uv` | Python 3.14.6 |
| Python 3.13 local | nao localizado pelo launcher `py -3.13` |
| Black em `pyproject.toml` | `black>=24.4,<26.0` |
| Black em `uv.lock` | `25.12.0` |
| Pytest em `uv.lock` | `8.4.2` |
| `uv lock --check` | passou |

Como Python 3.13 nao foi localizado localmente pelo launcher `py`, a validacao
definitiva nessa versao continua dependendo do CI. A validacao local foi feita
com Python 3.14.6, que satisfaz formalmente o especificador `>=3.13`, mas nao
equivale a homologacao operacional completa nessa versao.

## Baseline antes da atualizacao

Todos os comandos oficiais executados antes da atualizacao passaram:

| Comando | Resultado | Duracao aproximada |
| --- | --- | ---: |
| `uv run --frozen black . --check` | passou | 1.99 s |
| `uv run --frozen ruff check .` | passou | 1.62 s |
| `uv run --frozen mypy src tests` | passou, 129 arquivos | 3.56 s |
| `uv run --frozen pytest` | passou, 595 testes | 117.69 s |
| `uv run --frozen pytest --cov=src/eletrocopilot --cov-report=term-missing` | passou, 595 testes, 93% | 98.76 s |
| `uv run --frozen mkdocs build --strict` | passou | 10.95 s |

O Black 25.12.0 informou que 130 arquivos seriam deixados inalterados.

## Alteracao realizada

Em `pyproject.toml`, a dependencia direta do Black foi alterada de:

```toml
"black>=24.4,<26.0"
```

para:

```toml
"black==26.3.1"
```

O lockfile foi atualizado com o comando direcionado:

```powershell
work\uv-runtime\Scripts\uv.exe lock --upgrade-package black==26.3.1
```

Resultado do comando:

- codigo de saida: `0`;
- pacote atualizado: `black v25.12.0 -> v26.3.1`;
- nenhum outro pacote teve versao alterada.

## Controle do lockfile

A comparacao programatica antes/depois do `uv.lock` encontrou apenas uma
mudanca de versao:

| Pacote | Antes | Depois |
| --- | --- | --- |
| `black` | 25.12.0 | 26.3.1 |

Pacotes explicitamente conferidos e preservados:

| Pacote | Antes | Depois |
| --- | --- | --- |
| `pytest` | 8.4.2 | 8.4.2 |
| `pytest-cov` | 6.3.0 | 6.3.0 |
| `ruff` | 0.15.20 | 0.15.20 |
| `mypy` | 1.20.2 | 1.20.2 |
| `mkdocs` | 1.6.1 | 1.6.1 |
| `matplotlib` | 3.11.0 | 3.11.0 |
| `pydantic` | 2.13.4 | 2.13.4 |
| `reportlab` | 4.5.1 | 4.5.1 |
| `sqlalchemy` | 2.0.51 | 2.0.51 |
| `streamlit` | 1.59.0 | 1.59.0 |

Mudancas no `uv.lock` ficaram restritas ao bloco do Black: versao, URLs, hashes,
tamanhos e metadados de artefatos de distribuicao do proprio Black. Nao houve
alteracao transitiva nao relacionada.

## Sincronizacao local

O ambiente local foi sincronizado com o lockfile ja gerado:

```powershell
work\uv-runtime\Scripts\uv.exe sync --frozen --group dev
```

Resultado:

- codigo de saida: `0`;
- Black instalado: `26.3.1`;
- Pytest instalado: `8.4.2`;
- Black 25.12.0 foi removido;
- Black 26.3.1 foi instalado;
- o pacote local `eletrocopilot` foi reconstruido a partir da arvore atual.

## Validacoes posteriores

Todos os portoes oficiais executados depois da atualizacao passaram:

| Comando | Resultado | Duracao aproximada |
| --- | --- | ---: |
| `uv lock --check` | passou | 0.14 s |
| `uv run --frozen black . --check` | passou | 2.61 s |
| `uv run --frozen ruff check .` | passou | 0.24 s |
| `uv run --frozen mypy src tests` | passou, 129 arquivos | 1.16 s |
| `uv run --frozen pytest` | passou, 595 testes | 91.75 s |
| `uv run --frozen pytest --cov=src/eletrocopilot --cov-report=term-missing` | passou, 595 testes, 93% | 104.51 s |
| `uv run --frozen mkdocs build --strict` | passou | 3.60 s |

O Black 26.3.1 informou que 130 arquivos seriam deixados inalterados. Nenhum
arquivo foi reformatado.

## Nova auditoria

Os artefatos temporarios foram gerados em
`work/security-audit/fase-22c2a1/`, pasta ignorada pelo Git.

Foram exportados novamente:

- `requirements-production.txt`;
- `requirements-all.txt`.

Em seguida foram executados quatro scans isolados:

```powershell
uv tool run pip-audit -r work\security-audit\fase-22c2a1\requirements-production.txt --no-deps --progress-spinner off --format json
uv tool run pip-audit -r work\security-audit\fase-22c2a1\requirements-production.txt --no-deps --progress-spinner off --vulnerability-service osv --format json
uv tool run pip-audit -r work\security-audit\fase-22c2a1\requirements-all.txt --no-deps --progress-spinner off --format json
uv tool run pip-audit -r work\security-audit\fase-22c2a1\requirements-all.txt --no-deps --progress-spinner off --vulnerability-service osv --format json
```

Resultados:

| Conjunto | Fonte | Codigo | Resultado |
| --- | --- | ---: | --- |
| Producao | PyPI | 0 | nenhuma vulnerabilidade conhecida nos pacotes representados |
| Producao | OSV | 0 | nenhuma vulnerabilidade conhecida nos pacotes representados |
| Completo | PyPI | 1 | apenas Pytest permaneceu reportado |
| Completo | OSV | 1 | Pytest permaneceu reportado, duplicado na saida OSV |

Resumo parseado:

| Conjunto | Black | Pytest | Vulnerabilidades |
| --- | --- | --- | --- |
| Producao PyPI | ausente | ausente | 0 |
| Producao OSV | ausente | ausente | 0 |
| Completo PyPI | 26.3.1 | 8.4.2 | PYSEC-2026-1845 |
| Completo OSV | 26.3.1 | 8.4.2 | PYSEC-2026-1845 duplicado |

Os achados `PYSEC-2026-2121` e `PYSEC-2026-2120` nao aparecem mais nos scanners
executados apos a atualizacao do Black.

## Status dos achados

| Achado | Status apos a fase | Justificativa |
| --- | --- | --- |
| DEP-001 | corrigido | Black esta em 26.3.1, scanners nao reportam os achados anteriores, Black check, testes, Ruff, MyPy e MkDocs passaram |
| DEP-002 | aberto | Pytest permanece em 8.4.2 e ainda aparece na auditoria completa |
| OPS-GH-001 | aberto | `SECURITY.md` nao foi criado nesta fase |
| `packaging==26.2` | inconclusivo | continua ausente dos JSONs do `pip-audit`, conforme limitacao registrada na Fase 22C.1 |

## Limitacoes

- Validacao local executada em Python 3.14.6; CI continua sendo a referencia
  operacional em Python 3.13.
- A auditoria depende das fontes consultadas pelo `pip-audit` na data da fase.
- A cobertura de `packaging==26.2` continua inconclusiva porque o pacote nao
  aparece nos JSONs do `pip-audit`.
- O achado do Pytest nao foi tratado por decisao de escopo.
- Nenhum ajuste de codigo, teste ou configuracao foi feito para acomodar o novo
  Black.

## Proximos passos

Proximas fases recomendadas:

- Fase 22C.2a.2: tratamento controlado do achado do Pytest, se aprovado.
- Fase 22C.2b: criacao documental do `SECURITY.md`.
- Fase 22C.3: checklist visual do GitHub e Streamlit Cloud.
- Fase 22C.4: revisao das dependencias aparentemente nao utilizadas.
