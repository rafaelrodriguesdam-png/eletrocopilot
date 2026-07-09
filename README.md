# EletroCopilot

Assistente inteligente para projetistas eletricos residenciais.

O EletroCopilot sera um copiloto para tecnicos e engenheiros na elaboracao de
projetos eletricos residenciais. A IA nao executara calculos de engenharia: ela
sera usada apenas para interpretar linguagem natural, organizar dados e explicar
resultados produzidos por algoritmos deterministicos em Python.

## Estado Atual

Fase 0: fundacao arquitetural.

Ainda nao existem calculos da ABNT NBR 5410, integracao com IA, banco de dados,
interface Streamlit ou geracao de PDF. Esta fase cria a base profissional para
que essas partes sejam adicionadas com baixo acoplamento.

## Arquitetura

```text
Usuario
  -> Interface
  -> DTOs / Casos de uso
  -> Dominio
  -> Motor deterministico de engenharia
  -> Resultados rastreaveis
  -> Explicacao / Relatorio
```

Principios adotados:

- Clean Architecture.
- Domain-Driven Design leve.
- Ports and Adapters.
- Regras normativas versionadas.
- Separacao estrita entre IA e calculos de engenharia.

## Estrutura

```text
src/eletrocopilot/
  presentation/      Adaptadores de interface, futuramente Streamlit.
  application/       Casos de uso, DTOs e portas.
  domain/            Entidades, objetos de valor e invariantes.
  engineering/       Motor deterministico de engenharia.
  standards/         Regras normativas versionadas.
  infrastructure/    Banco, PDF, IA, graficos e configuracoes concretas.
  shared/            Utilidades compartilhadas de baixo risco.
tests/               Testes unitarios, integracao e golden tests.
docs/                Documentacao tecnica e decisoes arquiteturais.
assets/              Recursos visuais e estaticos.
scripts/             Automacoes de desenvolvimento.
```

## Ambiente

Requisito: Python 3.13+ e uv.

```bash
uv sync --group dev
uv run pytest
uv run ruff check .
uv run black --check .
uv run mypy src tests
uv run mkdocs serve
```

## Licenca

MIT.
