# Fase 15.3 - ADRs de decisoes arquiteturais

## Objetivo

A Fase 15.3 documenta decisoes arquiteturais importantes do EletroCopilot por
meio de ADRs curtos. A fase e exclusivamente documental e nao altera codigo de
producao, testes, interface, JSON, CI ou motor de engenharia.

## ADRs criados

- ADR 0001 - Usar Streamlit como interface local do MVP.
- ADR 0002 - Manter motor de engenharia deterministico.
- ADR 0003 - Bloquear condutores sem dados oficiais/licenciados.
- ADR 0004 - Usar JSON local antes de banco de dados.
- ADR 0005 - Usar Pydantic como porteiro do JSON.
- ADR 0006 - Adotar GitHub Actions minimo.
- ADR 0007 - Nao afirmar conformidade completa com a NBR 5410.

## Decisoes reforcadas

Os ADRs registram que o MVP e local, academico e preliminar. A interface nao
executa calculos eletricos, a IA futura nao deve calcular, o JSON salva apenas
dados de entrada, o CI nao faz deploy e o sistema nao declara conformidade
completa com a NBR 5410.

## Limites da fase

Nao foram implementados CSV, Excel, graficos, PDF, IA, banco de dados, login,
deploy, Docker, FastAPI, dados normativos reais/licenciados, disjuntores, queda
de tensao, DR, DPS, eletrodutos, planta eletrica, diagrama unifilar, selecao
final de cabos ou calculos eletricos novos.
