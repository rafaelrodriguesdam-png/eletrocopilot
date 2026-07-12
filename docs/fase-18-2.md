# Fase 18.2 - QA ampliado da interface

## Objetivo

Esta fase fortalece a protecao da interface Streamlit por meio de testes de
jornada, regressao de `session_state`, erros, JSON, CSV e graficos. O foco e
detectar regressao no uso real do MVP sem redesenhar a interface e sem alterar o
motor de engenharia.

## Escopo executado

- Criacao de helpers compartilhados para AppTest.
- Jornada manual completa com ambientes, multiplas TUEs, edicao, cancelamento,
  remocao, resultados, CSV, graficos e JSON.
- Jornada do exemplo residencial com confirmacao de substituicao.
- Jornada de erros para ambiente invalido, carga invalida, projeto sem
  ambientes e JSON invalido.
- Regressao de `session_state` para modos de edicao, confirmacao pendente,
  importacao JSON e formularios reutilizaveis.
- Documentacao de QA ampliado e smoke test manual.

## Decisoes tecnicas

Os testes usam Streamlit AppTest como principal ferramenta de comportamento de
interface. As selecoes preferem labels visiveis e estado final, evitando indices
visuais frageis. Helpers puros ficaram fora dos arquivos de teste principais
para reduzir repeticao sem criar uma abstracao grande demais.

`pytest-cov` ja existe no grupo de desenvolvimento. Por isso, a cobertura
informativa pode ser rodada sem nova dependencia e sem meta rigida de
percentual. Ela continua sendo diagnostico, nao criterio isolado de qualidade.

## Limites

Esta fase nao implementa PDF, IA, banco, login, deploy, disjuntores, queda de
tensao, DR, DPS, eletrodutos, diagrama unifilar, planta eletrica, cabos finais
ou novas regras normativas.

Tambem nao muda o schema JSON, nao cria importacao CSV, nao adiciona Playwright,
nao cria painel de QA na UI e nao altera o motor de engenharia.

## Como rodar

Testes focados da interface:

```powershell
uv run pytest tests/unit/presentation/ -q
```

Suite completa:

```powershell
uv run pytest
```

Cobertura informativa:

```powershell
uv run pytest --cov=src/eletrocopilot --cov-report=term-missing
```

Resultado informativo medido nesta fase:

- Cobertura total: 92%.
- `presentation/streamlit/app.py`: 93%.
- `presentation/streamlit/flow.py`: 98%.
- `presentation/streamlit/json_local.py`: 94%.
- `presentation/streamlit/csv_export.py`: 100%.
- `presentation/streamlit/charts.py`: 100%.
- Lacunas relevantes restantes ficam principalmente em ramos defensivos,
  tratamentos raros de erro e mensagens temporarias; nao foi criada meta rigida
  de percentual.

Validacao completa antes de revisao:

```powershell
uv run black .
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run mkdocs build --strict
git diff --check
```

## Pendencias

- Continuar tratando cobertura como indicador, nao como meta arbitraria.
- Em fases futuras, avaliar testes de acessibilidade visual somente quando isso
  for aprovado como escopo separado.
- Se uma fase futura alterar textos do relatorio ou layout principal, revisar
  snapshots e testes de AppTest antes de aceitar a mudanca.
