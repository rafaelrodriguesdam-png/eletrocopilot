# Fase 22C.2c - Requisito minimo do Streamlit

## Objetivo

Elevar somente o requisito minimo declarado do Streamlit de
`streamlit>=1.36,<2.0` para `streamlit>=1.54.0,<2.0`, sem atualizar o pacote
resolvido, outras dependencias, codigo de produto ou testes.

## Contexto

A fase foi iniciada na branch `fase-22c2c-endurecer-streamlit`, a partir do
commit `50ee2ef`. A arvore estava limpa.

O executavel local autorizado informou `uv 0.11.28`. Esse resultado diverge da
versao `0.11.29` registrada no contexto inicial, por isso a evidencia desta fase
usa a versao efetivamente observada no executavel
`work/uv-runtime/Scripts/uv.exe`.

Antes da mudanca:

- requisito declarado: `streamlit>=1.36,<2.0`;
- versao resolvida e instalada: `1.59.0`;
- lockfile: 85 entradas de pacotes;
- testes: 595 aprovados;
- cobertura total: 93%.

## Decisao

O novo limite minimo e `1.54.0`, mantendo o limite superior `<2.0`. Esta fase
altera o contrato de compatibilidade do projeto, mas nao afirma corrigir uma
vulnerabilidade e nao executa atualizacao geral de dependencias.

A versao `1.59.0` ja satisfazia o novo intervalo. Portanto, o lockfile precisou
atualizar somente o especificador do requisito direto do projeto; a versao
resolvida do Streamlit e todas as demais versoes permaneceram inalteradas.

## Alteracoes

- `pyproject.toml`: requisito minimo do Streamlit elevado para `1.54.0`;
- `uv.lock`: metadado `requires-dist` alinhado ao novo intervalo;
- `docs/fase-22c2c.md`: registro da fase;
- `docs/index.md`: descoberta da fase;
- `docs/roadmap.md`: historico e limitacoes;
- `mkdocs.yml`: navegacao;
- `openspec/changes/raise-streamlit-minimum-version/`: contrato da mudanca.

## Comparacao do lockfile

O `uv lock --check` passou antes da alteracao. Depois da mudanca em
`pyproject.toml`, o comando informou corretamente que o lockfile precisava ser
atualizado.

Foi executado `uv lock` sem `--upgrade`. A comparacao programatica entre
`HEAD:uv.lock` e o arquivo atualizado mostrou:

- 85 entradas antes e 85 depois;
- nenhuma alteracao no conjunto `nome + versao`;
- Streamlit `1.59.0` antes e depois;
- somente o especificador `>=1.36,<2.0` mudou para `>=1.54.0,<2.0`.

## Baseline

| Portao | Resultado |
| --- | --- |
| `uv lock --check` | aprovado |
| Black | 130 arquivos inalterados |
| Ruff | aprovado |
| MyPy | 129 arquivos sem erros |
| Pytest | 595 testes aprovados em 94.25 s |
| Pytest com cobertura | 595 testes, cobertura total de 93% em 90.17 s |
| MkDocs strict | aprovado em 2.46 s |
| `git diff --check` | aprovado |

O MkDocs emitiu somente o aviso upstream ja conhecido do Material for MkDocs
sobre mudancas futuras no MkDocs 2.0. O aviso nao falhou o build e nao esta
relacionado ao requisito minimo do Streamlit.

## Validacao posterior

Os mesmos portoes do baseline foram repetidos depois das alteracoes:

| Portao | Resultado final |
| --- | --- |
| `uv lock --check` | aprovado, 85 pacotes resolvidos |
| Black | 130 arquivos inalterados |
| Ruff | aprovado |
| MyPy | 129 arquivos sem erros |
| Pytest | 595 testes aprovados em 89.30 s |
| Pytest com cobertura | 595 testes, cobertura total de 93% em 96.98 s |
| MkDocs strict | aprovado em 2.82 s |
| `git diff --check` | aprovado |
| `git-flow.ps1 verificar` | aprovado, sem alterar arquivos |

A revisao humana do diff permanece obrigatoria antes de qualquer commit ou
integracao.

## Auditoria final de dependencias

As dependencias foram exportadas do `uv.lock` e auditadas sequencialmente com
o `pip-audit`, sem `--fix`, sem `--ignore-vuln` e sem atualizacao de pacotes.
As evidencias foram mantidas somente em `work/security-audit/fase-22c2c/`, que
permanece ignorado pelo Git.

| Conjunto | Fonte | Pacotes exportados | Dependencias representadas | Achados | Codigo de saida |
| --- | --- | ---: | ---: | ---: | ---: |
| Producao | PyPI Advisory Database | 57 | 56 | 0 | 0 |
| Producao | OSV | 57 | 56 | 0 | 0 |
| Completo | PyPI Advisory Database | 84 | 83 | 0 | 0 |
| Completo | OSV | 84 | 83 | 0 | 0 |

O `streamlit==1.59.0` foi representado nos quatro resultados, sempre com lista
de vulnerabilidades vazia. O identificador `CVE-2026-33682` nao apareceu como
identificador principal nem como alias, e nenhuma outra vulnerabilidade foi
encontrada nas dependencias efetivamente representadas.

O pacote `packaging==26.2` consta nos dois arquivos de requisitos exportados,
mas nao aparece em nenhum dos quatro resultados JSON. Por isso, sua cobertura
nesta auditoria e inconclusiva. A omissao nao foi interpretada como ausencia ou
presenca de vulnerabilidade, e nenhuma causa foi presumida.

O aviso do `pip-audit` sobre o uso de `--no-deps` com requisitos sem hashes foi
classificado como operacional, nao como achado de seguranca. A criacao
transitoria do ambiente da ferramenta pelo `uv tool run` tambem nao alterou as
dependencias do projeto. A auditoria nao modificou pacotes nem arquivos
versionados; criou somente evidencias temporarias sob `work/`.

## Fora do escopo

- atualizar a versao resolvida do Streamlit;
- atualizar qualquer dependencia nao relacionada;
- alterar codigo de produto, testes ou CI;
- alterar interface, calculos, dominio, JSON, CSV ou relatorios;
- executar commit, push, merge, integracao ou deploy.

## Limitacoes

- a validacao local usa Python 3.14.6; o projeto declara Python 3.13 ou superior;
- elevar o requisito minimo nao prova ausencia de vulnerabilidades;
- a fase nao valida configuracoes remotas da beta;
- o aviso upstream do Material for MkDocs permanece fora do escopo;
- a divergencia entre o `uv 0.11.29` esperado e o `uv 0.11.28` observado deve
  permanecer registrada, sem atualizacao automatica da ferramenta.
