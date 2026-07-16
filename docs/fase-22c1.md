# Fase 22C.1 - Auditoria de dependencias e inventario operacional da beta

## Objetivo

Realizar uma auditoria reprodutivel e somente leitura sobre dependencias,
inventario do repositorio, higiene de segredos e itens operacionais que exigem
confirmacao humana no GitHub e no Streamlit Community Cloud.

Esta fase nao corrige vulnerabilidades, nao atualiza dependencias, nao altera
versoes, nao altera codigo de produto e nao modifica configuracoes externas.

## Data e ambiente

Auditoria iniciada em `2026-07-15T17:02:19-03:00`.

| Item | Valor observado |
| --- | --- |
| Branch | `fase-22c1-auditoria-dependencias-beta` |
| Sistema operacional | Microsoft Windows 10.0.26200 x64 |
| `uv` | `uv 0.11.28` |
| Python usado por `uv run --frozen python --version` | Python 3.14.6 |
| Python exigido pelo projeto | `>=3.13` |
| Python usado no CI | 3.13 |
| Streamlit | 1.59.0 |
| pip-audit | 2.10.1 |

Observacao: Python 3.14.6 satisfaz formalmente o especificador `>=3.13`, mas
isso nao equivale a homologacao operacional completa nessa versao. O CI oficial
permanece em Python 3.13, e a versao remota do Streamlit ainda requer
confirmacao visual.

## Metodologia

Foram lidos os documentos de governanca, auditoria anterior, configuracoes do
projeto, `pyproject.toml`, `uv.lock`, `.gitignore`, `.streamlit/config.toml`,
workflows em `.github/workflows/`, README e documentos de seguranca existentes.

Foram usados apenas comandos de leitura ou geracao de artefatos temporarios em
`work/security-audit/`, que permanece ignorado pelo Git:

- `uv tree --frozen`;
- `uv export --help`;
- `uv export --frozen --no-dev --format requirements.txt --no-hashes --no-emit-project`;
- `uv export --frozen --all-groups --format requirements.txt --no-hashes --no-emit-project`;
- `uv tool run pip-audit --help`;
- `uv tool run pip-audit --version`;
- quatro execucoes de `pip-audit` com `-r` apontando explicitamente para os
  arquivos de requisitos exportados;
- inspecao somente leitura dos arquivos rastreados pelo Git.

Nao foram usados `--fix`, atualizacao automatica, alteracao de lockfile,
instalacao permanente de `pip-audit` no projeto ou edicao de dependencias.

### Comandos reproduziveis do pip-audit

Os artefatos brutos permanecem em `work/security-audit/`, que e ignorado pelo
Git. O manifesto temporario `work/security-audit/pip-audit-command-log.txt`
registra os comandos, os arquivos de saida, codigos de saida e horarios dos
quatro scans.

#### Producao - PyPI Advisory Database

```powershell
uv tool run pip-audit -r work/security-audit/requirements-production.txt --no-deps --progress-spinner off --format json
```

- Requisitos: `work/security-audit/requirements-production.txt`.
- Fonte: PyPI Advisory Database, padrao do `pip-audit`.
- Formato: JSON.
- Saida JSON: `work/security-audit/pip-audit-production-pypi.json`.
- Log textual: `work/security-audit/pip-audit-production-pypi-json.log`.
- Horario do resultado JSON: `2026-07-15T17:09:07-03:00`.
- Codigo de saida: `0`.

#### Producao - OSV

```powershell
uv tool run pip-audit -r work/security-audit/requirements-production.txt --no-deps --progress-spinner off --vulnerability-service osv --format json
```

- Requisitos: `work/security-audit/requirements-production.txt`.
- Fonte: OSV.
- Formato: JSON.
- Saida JSON: `work/security-audit/pip-audit-production-osv.json`.
- Log textual: `work/security-audit/pip-audit-production-osv-json.log`.
- Horario do resultado JSON: `2026-07-15T17:13:11-03:00`.
- Codigo de saida: `0`.

#### Completo - PyPI Advisory Database

```powershell
uv tool run pip-audit -r work/security-audit/requirements-all.txt --no-deps --progress-spinner off --format json
```

- Requisitos: `work/security-audit/requirements-all.txt`.
- Fonte: PyPI Advisory Database, padrao do `pip-audit`.
- Formato: JSON.
- Saida JSON: `work/security-audit/pip-audit-all-pypi.json`.
- Log textual: `work/security-audit/pip-audit-all-pypi-json.log`.
- Horario do resultado JSON: `2026-07-15T17:16:52-03:00`.
- Codigo de saida: `1`.

#### Completo - OSV

```powershell
uv tool run pip-audit -r work/security-audit/requirements-all.txt --no-deps --progress-spinner off --vulnerability-service osv --format json
```

- Requisitos: `work/security-audit/requirements-all.txt`.
- Fonte: OSV.
- Formato: JSON.
- Saida JSON: `work/security-audit/pip-audit-all-osv.json`.
- Log textual: `work/security-audit/pip-audit-all-osv-json.log`.
- Horario do resultado JSON: `2026-07-15T17:22:01-03:00`.
- Codigo de saida: `1`.

## Inventario de dependencias

### Dependencias diretas de producao

Definidas em `pyproject.toml`:

| Pacote | Restricao declarada | Versao resolvida |
| --- | --- | --- |
| `matplotlib` | `>=3.9,<4.0` | 3.11.0 |
| `pydantic` | `>=2.8,<3.0` | 2.13.4 |
| `reportlab` | `>=4.2,<5.0` | 4.5.1 |
| `sqlalchemy` | `>=2.0,<3.0` | 2.0.51 |
| `streamlit` | `>=1.36,<2.0` | 1.59.0 |

### Dependencias diretas de desenvolvimento

Grupo `dev` em `pyproject.toml`:

| Pacote | Restricao declarada | Versao resolvida |
| --- | --- | --- |
| `black` | `>=24.4,<26.0` | 25.12.0 |
| `mkdocs` | `>=1.6,<2.0` | 1.6.1 |
| `mkdocs-material` | `>=9.5,<10.0` | 9.7.6 |
| `mypy` | `>=1.11,<2.0` | 1.20.2 |
| `pytest` | `>=8.3,<9.0` | 8.4.2 |
| `pytest-cov` | `>=5.0,<7.0` | 6.3.0 |
| `ruff` | `>=0.5,<1.0` | 0.15.20 |

### Quantidades resolvidas

| Conjunto | Quantidade |
| --- | ---: |
| Pacotes no `uv.lock` | 85 |
| Exportacao de producao | 57 |
| Exportacao completa | 84 |

A diferenca entre `uv.lock` e a exportacao completa ocorre porque a exportacao
foi feita sem emitir o projeto raiz.

### Dependencias transitivas de producao

A exportacao de producao incluiu, entre outras, `altair`, `anyio`, `attrs`,
`certifi`, `charset-normalizer`, `click`, `gitpython`, `jinja2`, `jsonschema`,
`numpy`, `packaging`, `pandas`, `pillow`, `protobuf`, `pyarrow`, `requests`,
`starlette`, `tenacity`, `urllib3`, `uvicorn`, `watchdog` e `websockets`.

O inventario bruto com todas as versoes foi mantido temporariamente em
`work/security-audit/requirements-production.txt` e nao deve ser versionado.

### Dependencias candidatas a revisao futura

Uma busca estatica por imports diretos em `src/` e `tests/` nao encontrou uso
direto de:

- `matplotlib`;
- `reportlab`;
- `sqlalchemy`.

Isso nao e achado de vulnerabilidade e nao autoriza remocao automatica. Esses
pacotes existem por planejamento de fases futuras ou historico arquitetural:
graficos, PDF e banco de dados. A recomendacao e revisar em fase propria se
essas dependencias devem permanecer como producao, serem movidas para grupo
opcional ou serem removidas quando o escopo real estiver decidido.

## Resultados de producao

Foram auditadas as dependencias de producao com as fontes PyPI Advisory Database
e OSV, usando `pip-audit` isolado por `uv tool run`.

Resultado:

> Nenhuma vulnerabilidade conhecida foi encontrada pelas fontes consultadas na
> data da auditoria.

Codigos de saida:

| Conjunto | Fonte | Codigo |
| --- | --- | ---: |
| Producao | PyPI | 0 |
| Producao | OSV | 0 |

Essa conclusao e limitada aos pacotes efetivamente representados nos JSONs do
`pip-audit`, versoes, fontes e data da auditoria. Ela nao declara que o projeto
esta seguro nem substitui revisao humana, secret scanning especializado ou
monitoramento continuo.

## Resultados completos

Ao incluir dependencias de desenvolvimento, foram encontrados achados em
ferramentas de desenvolvimento:

| Pacote | Versao | Identificador | Aliases | Versao corrigida |
| --- | --- | --- | --- | --- |
| `black` | 25.12.0 | PYSEC-2026-2121 | CVE-2026-32274, GHSA-3936-cmfr-pm3m | 26.3.1 |
| `black` | 25.12.0 | PYSEC-2026-2120 | CVE-2026-31900, GHSA-v53h-f6m7-xcgm | 26.3.0 |
| `pytest` | 8.4.2 | PYSEC-2026-1845 | CVE-2025-71176, GHSA-6w46-j5rx-g56g | 9.0.3 |

Codigos de saida:

| Conjunto | Fonte | Codigo |
| --- | --- | ---: |
| Completo | PyPI | 1 |
| Completo | OSV | 1 |

O codigo 1 do `pip-audit` foi interpretado como "vulnerabilidades encontradas",
nao como falha operacional da ferramenta.

### Divergencia entre fontes

PyPI e OSV apontaram os mesmos identificadores unicos. A saida OSV repetiu
alguns registros de `black` e `pytest`, aumentando a contagem bruta para 5, mas
sem adicionar identificadores diferentes.

### Cobertura observada dos resultados JSON

A comparacao programatica entre os requirements exportados e os JSONs do
`pip-audit` mostrou a seguinte cobertura observada:

| Conjunto | Requirements exportados | Entradas nos JSONs | Diferenca observada |
| --- | ---: | ---: | --- |
| Producao PyPI | 57 | 56 | `packaging==26.2` ausente |
| Producao OSV | 57 | 56 | `packaging==26.2` ausente |
| Completo PyPI | 84 | 83 | `packaging==26.2` ausente |
| Completo OSV | 84 | 83 | `packaging==26.2` ausente |

Para investigar sem supor a causa, foi criado temporariamente
`work/security-audit/requirements-packaging-only.txt` com:

```text
packaging==26.2
```

Foram executados dois scans isolados:

```powershell
uv tool run pip-audit -r work/security-audit/requirements-packaging-only.txt --no-deps --progress-spinner off --format json
```

- Fonte: PyPI Advisory Database.
- Saida JSON: `work/security-audit/pip-audit-packaging-pypi.json`.
- Log textual: `work/security-audit/pip-audit-packaging-pypi.log`.
- Codigo de saida: `0`.
- Resultado JSON observado: `dependencies: []`.

```powershell
uv tool run pip-audit -r work/security-audit/requirements-packaging-only.txt --no-deps --progress-spinner off --vulnerability-service osv --format json
```

- Fonte: OSV.
- Saida JSON: `work/security-audit/pip-audit-packaging-osv.json`.
- Log textual: `work/security-audit/pip-audit-packaging-osv.log`.
- Codigo de saida: `0`.
- Resultado JSON observado: `dependencies: []`.

Limitacao da evidencia: mesmo no scan isolado, `packaging==26.2` nao apareceu
como entrada de dependencia nos JSONs do `pip-audit`. Portanto, a cobertura de
`packaging==26.2` fica classificada como inconclusiva nesta auditoria. Esta fase
nao afirma que `packaging` foi auditado nos scans conjuntos, nao afirma que ele
possui vulnerabilidade e nao inventa uma causa para a omissao.

## Inspecao de segredos

A inspecao somente leitura dos arquivos rastreados verificou:

- `.env`;
- `.streamlit/secrets.toml`;
- arquivos `.pem`, `.key`, `.p12`, `.pfx`;
- blocos `BEGIN PRIVATE KEY`;
- nomes e padroes comuns associados a credenciais;
- workflows;
- codigo e documentacao rastreados.

Nao foram encontrados arquivos sensiveis rastreados nas categorias verificadas.

Tambem foi confirmado por `git check-ignore` que estao ignorados:

- `.env`;
- `.streamlit/secrets.toml`;
- `.venv/`;
- `work/`;
- `site/`;
- `.agents/`;
- `normas_privadas/`;
- `normas_licenciadas/`;
- `private_norms/`;
- caches Python, Pytest, MyPy e Ruff.

Importante: `.agent/` e `.agents/` tem papeis diferentes. A pasta `.agent/`
contem instrucoes versionadas de governanca e esta rastreada no repositorio. A
pasta `.agents/` e destinada a artefatos locais de ferramenta/agente e esta
ignorada pelo `.gitignore`.

Uma busca ampla por palavras como `token`, `secret`, `password` e nomes
equivalentes gerou ocorrencias redigidas em documentacao, testes, mensagens
sentinela, listas de bloqueio e termos explicativos. Nenhum segredo real foi
confirmado. A inspecao local nao substitui secret scanning especializado no
GitHub ou ferramenta dedicada.

## Inventario do repositorio

| Item | Resultado |
| --- | --- |
| Arquivos rastreados | 288 |
| Bytes rastreados aproximados | 1.558.577 |
| Tamanho do pack Git | 650.21 KiB |
| Arquivos binarios detectados por heuristica NUL | nenhum |
| Bancos locais rastreados | nenhum |
| Arquivos gerados rastreados | nenhum |
| Dados reais de usuarios | nao identificados |
| Relatorios com dados sensiveis reais | nao identificados |

Maiores arquivos rastreados:

| Arquivo | Tamanho aproximado |
| --- | ---: |
| `uv.lock` | 321741 bytes |
| `src/eletrocopilot/presentation/streamlit/app.py` | 56343 bytes |
| `tests/unit/presentation/test_streamlit_json_local.py` | 33419 bytes |
| `src/eletrocopilot/presentation/streamlit/flow.py` | 27552 bytes |
| `tests/unit/presentation/test_streamlit_flow.py` | 26978 bytes |
| `src/eletrocopilot/standards/nbr5410/conductors.py` | 24393 bytes |
| `tests/snapshots/initial_memorial_simple.md` | 20465 bytes |
| `src/eletrocopilot/infrastructure/reports/consolidated_markdown.py` | 19535 bytes |
| `tests/snapshots/consolidated_report_simple.md` | 19298 bytes |
| `openspec/changes/appsec-beta-readonly/audit-report.md` | 19052 bytes |

## Checklist GitHub

Estados usados:

- Confirmado localmente: verificavel pelo repositorio local.
- Pendente de confirmacao visual: exige acesso ao GitHub.
- Problema encontrado: existe lacuna documentada.
- Nao aplicavel: nao se aplica ao estado atual.

| Item | Estado | Observacao |
| --- | --- | --- |
| Repositorio continua privado | Pendente de confirmacao visual | Exige tela do GitHub. |
| Branch padrao e `main` | Pendente de confirmacao visual | Exige configuracao remota. |
| GitHub Actions existe no repositorio | Confirmado localmente | `.github/workflows/ci.yml`. |
| Ultimo workflow esta verde | Pendente de confirmacao visual | Exige pagina Actions. |
| Dependency Graph habilitado | Pendente de confirmacao visual | Exige Settings/Security. |
| Dependabot Alerts habilitado | Pendente de confirmacao visual | Exige GitHub. |
| Quantidade de alertas abertos | Pendente de confirmacao visual | Exige GitHub. |
| Dependabot Security Updates habilitado | Pendente de confirmacao visual | Exige GitHub. |
| Secret Scanning disponivel/habilitado | Pendente de confirmacao visual | Depende do plano/configuracao. |
| Push Protection disponivel/habilitado | Pendente de confirmacao visual | Depende do plano/configuracao. |
| Actions permissions | Pendente de confirmacao visual | Workflow local usa `contents: read`, mas permissao global exige GitHub. |
| Colaboradores autorizados | Pendente de confirmacao visual | Exige GitHub. |
| Deploy keys | Pendente de confirmacao visual | Exige GitHub. |
| Webhooks | Pendente de confirmacao visual | Exige GitHub. |
| GitHub Apps instalados | Pendente de confirmacao visual | Exige GitHub. |
| Environments e secrets do Actions | Pendente de confirmacao visual | Exige GitHub. |
| Protecao da `main` | Pendente de confirmacao visual | Exige Branch protection ou Rulesets. |
| `SECURITY.md` | Problema encontrado | Arquivo ausente no repositorio local. |
| Ausencia de repositorio publico temporario | Pendente de confirmacao visual | Exige conta GitHub. |

## Checklist Streamlit Cloud

| Item | Estado | Observacao |
| --- | --- | --- |
| Beta oficial continua privada | Pendente de confirmacao visual | Exige painel Streamlit. |
| Repositorio associado e o oficial | Pendente de confirmacao visual | Exige painel Streamlit. |
| Branch associada e `main` | Pendente de confirmacao visual | Exige painel Streamlit. |
| Arquivo principal correto | Confirmado localmente | `streamlit_app.py` existe e chama a aplicacao. |
| Versao configurada do Python | Pendente de confirmacao visual | Exige painel/runtime remoto. |
| Nenhum secret desnecessario | Pendente de confirmacao visual | Exige painel Streamlit. |
| Lista de usuarios autorizados | Pendente de confirmacao visual | Exige painel Streamlit. |
| Logs sem segredos | Pendente de confirmacao visual | Exige logs remotos atuais. |
| Logs sem tracebacks sensiveis | Pendente de confirmacao visual | Exige logs remotos atuais. |
| Aplicacao inicia normalmente | Pendente de confirmacao visual | Exige acesso a beta. |
| Ultima versao integrada esta disponivel | Pendente de confirmacao visual | Exige painel Streamlit. |
| Nenhum laboratorio temporario permanece | Pendente de confirmacao visual | Exige conta Streamlit/GitHub. |
| Configuracoes de compartilhamento | Pendente de confirmacao visual | Exige painel Streamlit. |
| Analytics | Pendente de confirmacao visual | Exige painel Streamlit. |
| Recursos e mensagens de limite | Pendente de confirmacao visual | Exige painel Streamlit. |
| Procedimento de reboot | Pendente de confirmacao visual | Deve ser documentado/ensaiado. |
| Procedimento de retirada da beta em incidente | Pendente de confirmacao visual | Deve ser documentado/ensaiado. |

## Achados

### DEP-001 - Vulnerabilidades em `black` no conjunto de desenvolvimento

- Evidencia: `pip-audit` encontrou PYSEC-2026-2121 e PYSEC-2026-2120 para
  `black==25.12.0` no conjunto completo.
- Impacto: risco associado a ferramenta de desenvolvimento/CI, nao ao runtime
  da beta em producao.
- Probabilidade: baixa a media, dependente de uso de entradas nao confiaveis em
  comandos de formatacao ou GitHub Action especifica.
- Classificacao: confirmada somente em desenvolvimento.
- Certeza: alta para a presenca da versao vulneravel; media para aplicabilidade
  ao fluxo real do projeto.
- Recomendacao: avaliar upgrade controlado para Black 26.x em fase 22C.2a,
  rodando suite completa e revisando compatibilidade.
- Correcao imediata: nao executada nesta fase.
- Estado: aberto.

### DEP-002 - Vulnerabilidade em `pytest` no conjunto de desenvolvimento

- Evidencia: `pip-audit` encontrou PYSEC-2026-1845 para `pytest==8.4.2`, com
  versao corrigida 9.0.3.
- Impacto: risco em ambiente de testes, especialmente ambientes Unix com
  diretorios temporarios compartilhados. Nao e dependencia de runtime da beta.
- Probabilidade: baixa a media, mais relevante para CI ou maquinas
  compartilhadas.
- Classificacao: confirmada somente em desenvolvimento.
- Certeza: alta para a presenca da versao vulneravel; media para aplicabilidade
  operacional.
- Recomendacao: avaliar upgrade controlado para Pytest 9.0.3 em fase 22C.2a,
  com suite completa, AppTests e MkDocs.
- Correcao imediata: nao executada nesta fase.
- Estado: aberto.

### DEP-REVIEW-001 - Dependencias diretas sem import direto observado

- Evidencia: busca estatica nao encontrou import direto de `matplotlib`,
  `reportlab` ou `sqlalchemy` em `src/` e `tests/`.
- Impacto: possivel aumento de superficie de dependencia e tempo de instalacao.
- Probabilidade: media como oportunidade de organizacao; baixa como risco
  imediato.
- Classificacao: inconclusiva; candidato a revisao, nao vulnerabilidade.
- Certeza: alta para o resultado da busca estatica; baixa para conclusao de
  remocao, porque pode haver escopo futuro planejado.
- Recomendacao: decidir em fase futura se essas dependencias permanecem em
  producao, viram extras ou sao removidas quando PDF, graficos e banco forem
  realmente implementados.
- Correcao imediata: nao necessaria.
- Estado: inconclusivo.

### OPS-GH-001 - `SECURITY.md` ausente

- Evidencia: arquivo `SECURITY.md` nao existe no repositorio local.
- Impacto: colaboradores e testadores nao tem um ponto padrao de GitHub para
  relatar vulnerabilidades.
- Probabilidade: media quando houver mais colaboradores/testadores.
- Classificacao: problema operacional/documental.
- Certeza: alta.
- Recomendacao: criar `SECURITY.md` na Fase 22C.2b, alinhado a beta privada,
  canal de contato e regra de nao anexar dados sensiveis.
- Correcao imediata: nao executada nesta fase.
- Estado: aberto.

## Limitacoes

- A auditoria nao ativou Dependency Graph, Dependabot, Secret Scanning ou Push
  Protection.
- A auditoria nao acessou configuracoes administrativas do GitHub ou Streamlit.
- A auditoria nao substitui ferramenta dedicada de secret scanning.
- A auditoria nao verificou historico remoto com ferramentas de limpeza ou
  reescrita.
- A auditoria nao fez pentest, fuzzing, DAST, SAST dedicado ou varredura remota.
- A auditoria nao atualizou dependencias e nao provou que as versoes corrigidas
  sao compativeis.
- Artefatos brutos em `work/security-audit/` sao temporarios e nao devem entrar
  no commit.

## Recomendacoes

1. Planejar Fase 22C.2a para tratamento controlado dos achados de `black` e
   `pytest`, sem misturar com governanca documental.
2. Planejar Fase 22C.2b para criacao documental do `SECURITY.md`, sem atualizar
   dependencias.
3. Planejar Fase 22C.3 para checklist visual do GitHub e Streamlit Cloud.
4. Planejar Fase 22C.4 para revisar dependencias aparentemente nao utilizadas.
5. Revisar dependencias diretas sem uso atual quando PDF, banco e graficos forem
   priorizados de fato.
6. Manter a beta privada ate resolver ou aceitar formalmente os achados
   operacionais e de desenvolvimento.

## Proximos passos

As proximas fases recomendadas devem permanecer separadas:

- 22C.2a - tratamento controlado dos achados de `black` e `pytest`;
- 22C.2b - criacao documental do `SECURITY.md`;
- 22C.3 - checklist visual do GitHub e Streamlit Cloud;
- 22C.4 - revisao das dependencias aparentemente nao utilizadas.

Nao houve alteracao em:

- `src/`;
- `tests/`;
- `pyproject.toml`;
- `uv.lock`;
- `.github/`;
- configuracao remota do GitHub;
- configuracao do Streamlit Cloud;
- motor de engenharia;
- calculos;
- dominio;
- JSON;
- CSV;
- geracao, renderizacao ou protecao dos relatorios Markdown do produto;
- tratamento de erros.
