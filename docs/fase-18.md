# Fase 18 - UX e modo apresentacao

## Objetivo

A Fase 18 melhora a experiencia de uso da interface Streamlit e prepara o MVP
para uma demonstracao academica mais clara. A fase nao altera motor de
engenharia, calculos eletricos, JSON, Pydantic, CSV ou regras normativas.

## Melhorias de UX

- A tela inicial agora explica, em linguagem curta, o que o MVP faz.
- Os avisos de escopo preliminar e validacao profissional ficaram mais
  visiveis.
- As limitacoes principais foram agrupadas em um bloco expansivel.
- As ferramentas de JSON local foram organizadas em expanders para reduzir
  ruido visual durante a apresentacao.
- A geracao de resultados ganhou um bloco proprio com orientacao sobre o que
  sera atualizado.
- A area de resultados ganhou uma explicacao curta sobre como ler cada aba.
- A exportacao CSV ficou em uma secao expansivel apos os resultados.

## Modo apresentacao

Foi criada uma secao `Modo apresentacao` com roteiro de demonstracao:

1. Carregar o exemplo residencial.
2. Conferir ambientes e cargas especificas.
3. Gerar resultados.
4. Apresentar previsao, graficos, circuitos e condutores.
5. Apresentar memorial, materiais, relatorio, JSON e CSV.
6. Explicar os bloqueios e as fases futuras.

Essa secao nao executa calculos, nao altera dados e nao cria fluxo paralelo.
Ela apenas guia o apresentador durante a demonstracao local.

## O que nao foi alterado

- JSON local e modelos Pydantic.
- Exportacao CSV.
- Graficos da Fase 17.
- Motor de engenharia.
- Calculos eletricos.
- Regras normativas.
- GitHub Actions.

## Limites da fase

Os resultados continuam preliminares e academicos. O sistema nao afirma
conformidade completa com a NBR 5410, nao seleciona cabos finais, nao calcula
disjuntores, nao calcula queda de tensao e nao gera PDF.

Tambem nao foram implementados Excel, IA, banco de dados, autenticacao,
publicacao online, Docker, FastAPI, marketplace, fornecedores, orcamento
automatico, planta visual, pontos editaveis, DR, DPS, eletrodutos, diagrama
unifilar, planta eletrica, dados normativos reais/licenciados ou calculos novos.
