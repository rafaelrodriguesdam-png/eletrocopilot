# Fase 23K-D — Tela Revisar projeto

## Objetivo

Apresentar na interface Streamlit a revisão normativa determinística criada na
Fase 23K-C, sem recalcular regras elétricas na camada de apresentação.

A tela organiza achados, estados, severidades, fontes, evidências, hipóteses,
dependências bloqueantes, RulesetManifest e fingerprint. Identificadores e
hashes são exibidos somente como elementos de rastreabilidade.

## Arquitetura

A implementação adiciona DTOs imutáveis e um presenter dedicado em
`presentation/streamlit/review_presenter.py`.

O fluxo da interface:

1. executa o motor determinístico já existente;
2. constrói o pacote consolidado;
3. cria o fingerprint residencial;
4. chama `RevisarProjetoResidencial`;
5. transforma `ResidentialProjectReview` em DTOs somente leitura;
6. entrega esses DTOs à aba `Revisar projeto`.

O Streamlit não reimplementa fórmulas, classificação de achados ou regras
normativas.

## Conteúdo da tela

A nova aba apresenta:

- total de achados e contagem por estado;
- filtros por estado e severidade;
- tabela resumida;
- detalhes de cada achado;
- alvo, revisão humana, fontes, evidências e hipóteses;
- dependências bloqueantes;
- versão e estado do ruleset;
- hash do ruleset;
- fingerprint e identificação técnica do projeto.

## Significado dos estados

`Atendido` significa apenas que a verificação implementada passou dentro do
escopo declarado. Não representa certificação, aprovação profissional ou
conformidade normativa integral.

`Bloqueado` registra uma dependência objetiva que impede a verificação ou o
dimensionamento. A interface não remove o bloqueio nem inventa dados ausentes.

## Tratamento de erros

Falhas inesperadas durante a renderização da revisão usam a política segura da
camada de apresentação. Detalhes da exceção, caminhos locais e dados sensíveis
não são mostrados ao usuário.

## Escopo preservado

Esta fase não altera:

- cálculos elétricos;
- política residencial `v0.10`;
- RulesetManifest efetivo;
- fingerprints dos casos de referência;
- JSON público `1.0`;
- memorial, materiais, relatório e CSV;
- condutores finais, disjuntores, DR, DPS ou queda de tensão;
- banco de dados, login, PDF ou IA.

## Validação

```text
uv run black --check .
uv run ruff check .
uv run mypy src tests
uv run pytest tests/unit/presentation/test_streamlit_review_presenter.py -q
uv run pytest -q --tb=short
uv run mkdocs build --strict
git diff --check
```

## Próxima fase

A Fase 23K-E definirá o gate de governança, a concordância formal entre motor,
Ledger, relatórios e interface, a revisão humana e o critério para liberar a
Fase 24A.
