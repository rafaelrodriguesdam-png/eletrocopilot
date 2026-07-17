# Fase 22C.2a.2 - Correcao controlada do achado do Pytest

## Objetivo

Corrigir exclusivamente o achado `DEP-002` da Fase 22C.1, atualizando Pytest de
`8.4.2` para `9.0.3`.

A versao `9.0.3` foi escolhida por ser a versao corrigida indicada na auditoria
para o achado confirmado no conjunto de desenvolvimento:

| Identificador | Aliases | Versao corrigida |
| --- | --- | --- |
| PYSEC-2026-1845 | CVE-2025-71176, GHSA-6w46-j5rx-g56g | 9.0.3 |

O achado foi observado na Fase 22C.1 pelos scans completos executados com as
fontes PyPI Advisory Database e OSV. A classificacao e as limitacoes continuam
as registradas naquela auditoria historica.

Esta fase nao atualiza Black, `pytest-cov` ou qualquer outra ferramenta. Tambem
nao cria `SECURITY.md` e nao altera dependencias de producao, codigo de produto,
testes, CI, Streamlit, calculos, dominio, JSON, CSV, relatorios Markdown do
produto ou regras normativas.

## Escopo

Escopo permitido:

- alterar a dependencia direta do Pytest em `pyproject.toml`;
- atualizar o `uv.lock` de forma direcionada para Pytest `9.0.3`;
- sincronizar o ambiente a partir do lockfile congelado;
- executar a baseline antes e depois da atualizacao;
- executar nova auditoria com `pip-audit`;
- documentar as evidencias e o estado dos achados.

Fora do escopo:

- atualizar Black, `pytest-cov` ou qualquer outra dependencia;
- atualizar dependencias de producao;
- corrigir ou refatorar codigo e testes;
- alterar CI ou configuracao de ferramentas;
- criar `SECURITY.md`;
- fazer Git de escrita, commit, push, merge, integracao ou deploy.

## Estado inicial

| Item | Valor |
| --- | --- |
| Branch | `fase-22c2a2-atualizar-pytest` |
| Git status inicial | limpo |
| `uv` | `uv 0.11.28` |
| Python local via `uv` | Python 3.14.6 |
| Pytest em `pyproject.toml` | `pytest>=8.3,<9.0` |
| Pytest em `uv.lock` | `8.4.2` |
| Black em `uv.lock` | `26.3.1` |
| Pacotes resolvidos | 85 |
| `uv lock --check` | passou |

A validacao local usa Python 3.14.6, que satisfaz o requisito `>=3.13`, mas nao
substitui a execucao do CI em Python 3.13.

## Baseline antes da atualizacao

Todos os portoes executados antes da atualizacao passaram:

| Comando | Resultado | Duracao aproximada |
| --- | --- | ---: |
| `uv run --frozen black . --check` | passou, 130 arquivos inalterados | 1.14 s |
| `uv run --frozen ruff check .` | passou | 1.91 s |
| `uv run --frozen mypy src tests` | passou, 129 arquivos | 4.99 s |
| `uv run --frozen pytest` | passou, 595 testes | 118.08 s |
| `uv run --frozen pytest --cov=src/eletrocopilot --cov-report=term-missing` | passou, 595 testes, 93% | 104.89 s |
| `uv run --frozen mkdocs build --strict` | passou | 5.42 s |

O Pytest nao emitiu warnings na baseline. Black, Ruff e MyPy tambem nao
registraram warnings. O MkDocs Material exibiu um aviso informativo upstream
sobre futuras mudancas incompativeis no MkDocs 2.0; o build estrito concluiu
com codigo `0`, e nenhuma versao do MkDocs foi alterada nesta fase.

## Alteracao realizada

Em `pyproject.toml`, a dependencia direta do Pytest foi alterada de:

```toml
"pytest>=8.3,<9.0"
```

para:

```toml
"pytest==9.0.3"
```

O pin exato reduz ambiguidade nesta remediacao de seguranca e impede que uma
resolucao futura avance silenciosamente para outra versao durante a revisao da
fase.

O lockfile foi atualizado com o comando direcionado:

```powershell
work\uv-runtime\Scripts\uv.exe lock --upgrade-package pytest==9.0.3
```

Resultado:

- codigo de saida: `0`;
- pacote atualizado: `pytest v8.4.2 -> v9.0.3`;
- total resolvido preservado em 85 pacotes.

## Controle do lockfile

A comparacao programatica dos requisitos exportados antes e depois encontrou:

| Conjunto | Quantidade antes | Quantidade depois | Mudancas de versao |
| --- | ---: | ---: | --- |
| Producao | 57 | 57 | nenhuma |
| Completo | 84 | 84 | somente `pytest 8.4.2 -> 9.0.3` |

O diff do `uv.lock` ficou restrito ao especificador direto do Pytest e ao bloco
do proprio pacote: versao, URL, hash, tamanho e metadados dos artefatos. Nao
houve alteracao transitiva.

Black permaneceu em `26.3.1`, `pytest-cov` permaneceu em `6.3.0` e nenhuma
dependencia de producao ou outra ferramenta mudou.

## Sincronizacao local

O ambiente foi sincronizado sem nova resolucao:

```powershell
work\uv-runtime\Scripts\uv.exe sync --frozen --group dev
```

Resultado:

- codigo de saida: `0`;
- Pytest instalado: `9.0.3`;
- Black instalado: `26.3.1`;
- nenhuma outra versao foi alterada na comparacao do grafo.

## Validacoes posteriores

Todos os portoes executados com Pytest 9.0.3 passaram:

| Comando | Resultado | Duracao aproximada |
| --- | --- | ---: |
| `uv lock --check` | passou | 0.09 s |
| `uv run --frozen black . --check` | passou, 130 arquivos inalterados | 0.64 s |
| `uv run --frozen ruff check .` | passou | 0.11 s |
| `uv run --frozen mypy src tests` | passou, 129 arquivos | 9.86 s |
| `uv run --frozen pytest` | passou, 595 testes | 95.66 s |
| `uv run --frozen pytest --cov=src/eletrocopilot --cov-report=term-missing` | passou, 595 testes, 93% | 97.92 s |
| `uv run --frozen mkdocs build --strict` | passou | 3.02 s |

Nao foi necessario alterar codigo, testes, fixtures, plugins ou configuracao
para compatibilidade com Pytest 9.0.3.

O Pytest nao emitiu warnings nas execucoes posteriores. O mesmo aviso
informativo do MkDocs Material sobre o futuro MkDocs 2.0 permaneceu presente,
sem falhar o build e sem relacao com a atualizacao do Pytest.

## Nova auditoria

Os artefatos temporarios foram gerados em
`work/security-audit/fase-22c2a2/`, pasta ignorada pelo Git.

Foram exportados novamente os conjuntos de producao e completo. Em seguida,
quatro scans finais foram executados diretamente pelo executavel oficial do
`uv`, de forma sequencial e com limite operacional de cinco minutos por scan.
Todos usaram `-r`, `--no-deps`, `--progress-spinner off` e JSON. Nao foram
usados `--fix`, `--ignore-vuln` ou instalacao permanente da ferramenta.

| Conjunto | Fonte | Inicio | Fim | Duracao | Codigo | Entradas JSON | Achados |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Producao | PyPI | `2026-07-16T21:12:48-03:00` | `2026-07-16T21:13:35-03:00` | 46.71 s | 0 | 56 | 0 |
| Producao | OSV | `2026-07-16T21:13:46-03:00` | `2026-07-16T21:14:36-03:00` | 50.39 s | 0 | 56 | 0 |
| Completo | PyPI | `2026-07-16T21:14:50-03:00` | `2026-07-16T21:15:39-03:00` | 49.07 s | 0 | 83 | 0 |
| Completo | OSV | `2026-07-16T21:15:52-03:00` | `2026-07-16T21:16:55-03:00` | 62.80 s | 0 | 83 | 0 |

O manifesto reproduzivel esta em
`work/security-audit/fase-22c2a2/pip-audit-command-log.txt`. Stdout JSON e
stderr textual foram salvos separadamente para cada scan.

Uma tentativa anterior foi preservada em
`pip-audit-command-log-attempt1.txt`. Ela terminou com codigo `2` antes do scan
porque um caminho absoluto com espaco foi dividido incorretamente. Essa
tentativa nao integra os quatro resultados oficiais. Uma execucao completa
intermediaria feita com `Start-Process` tambem foi preservada como evidencia,
mas os resultados oficiais acima vieram das chamadas diretas e sequenciais ao
`uv` com caminhos relativos.

Os quatro logs registraram o warning do `pip-audit` de que `--no-deps` e
suportado, mas requisitos fixados deveriam preferencialmente possuir hashes.
O uso de `--no-deps` era requisito desta auditoria para analisar exatamente os
conjuntos exportados. O warning nao foi ocultado e nao alterou os codigos de
saida.

Nos dois JSONs completos, Pytest aparece como `9.0.3` e Black como `26.3.1`.
O achado `PYSEC-2026-1845` e os achados anteriores do Black,
`PYSEC-2026-2121` e `PYSEC-2026-2120`, nao foram reportados. Nenhum novo achado
foi observado nos quatro resultados.

A conclusao permanece limitada as dependencias representadas nos resultados
dos scanners. A diferenca historica de cobertura de `packaging==26.2` continua
inconclusiva e nao foi reinterpretada nesta fase.

## Status dos achados

| Achado | Status apos a fase | Justificativa |
| --- | --- | --- |
| DEP-001 | corrigido | Black permanece em 26.3.1 e nao foi reportado nos novos scans |
| DEP-002 | corrigido | Pytest esta em 9.0.3, o achado anterior desapareceu dos scans e todos os portoes passaram |
| OPS-GH-001 | aberto | `SECURITY.md` nao foi criado nesta fase |
| `packaging==26.2` | inconclusivo | continua fora das entradas JSON observadas, conforme limitacao da Fase 22C.1 |

## Limitacoes

- A validacao local foi executada em Python 3.14.6; o CI continua sendo a
  referencia operacional em Python 3.13.
- A auditoria representa as fontes consultadas pelo `pip-audit` na data da
  fase e nao prova ausencia futura de vulnerabilidades.
- Os resultados cobrem somente as dependencias efetivamente presentes nos
  JSONs dos scanners.
- A cobertura de `packaging==26.2` permanece inconclusiva.
- `SECURITY.md` e a governanca de reporte de vulnerabilidades permanecem fora
  desta fase.

## Proximos passos

Proximas fases recomendadas:

- Fase 22C.2b: criacao documental do `SECURITY.md`.
- Fase 22C.3: checklist visual do GitHub e Streamlit Cloud.
- Fase 22C.4: revisao das dependencias aparentemente nao utilizadas.
