# Fase 17 - Graficos no Streamlit

## Objetivo

A Fase 17 adiciona graficos simples na interface Streamlit para facilitar a
leitura visual dos resultados que o EletroCopilot ja calcula. A fase e
exclusivamente visual: nao cria regra eletrica nova, nao altera o motor de
engenharia e nao altera JSON, Pydantic ou CSV.

## Graficos adicionados

- Potencia por ambiente, usando a potencia total ja calculada na previsao de
  carga.
- Distribuicao por tipo de carga, agrupando visualmente as parcelas ja
  calculadas de iluminacao, TUG e TUE/equipamentos.
- Corrente por circuito, usando a corrente aparente ja calculada na fase de
  correntes.
- Potencia por circuito, usando a potencia total dos circuitos logicos
  sugeridos.

## Decisoes tecnicas

- Os helpers de preparacao ficam em
  `src/eletrocopilot/presentation/streamlit/charts.py`.
- Os helpers recebem `StreamlitFlowResult` e retornam listas simples de linhas
  para exibicao.
- A renderizacao fica em
  `src/eletrocopilot/presentation/streamlit/app.py`, em uma aba chamada
  `Graficos`.
- Foram usados graficos nativos do Streamlit (`st.bar_chart`) para evitar
  dependencia nova.
- Os graficos aparecem somente depois que o usuario gera resultados.

## O que os graficos nao fazem

Os graficos nao recalculam iluminacao, TUG, TUE, circuitos, correntes,
condutores ou materiais. Eles tambem nao exportam arquivos, nao salvam projeto,
nao acessam banco de dados e nao usam IA.

## Limites da fase

Os resultados continuam preliminares e academicos. O sistema nao afirma
conformidade completa com a NBR 5410, nao seleciona cabos finais, nao calcula
disjuntores, nao calcula queda de tensao e nao gera PDF.

Tambem nao foram implementados Excel, marketplace, conexao com fornecedores,
orcamento automatico, planta visual, pontos editaveis de tomadas/lampadas,
Docker, FastAPI, login, deploy, DR, DPS, eletrodutos, diagrama unifilar ou
dados normativos reais/licenciados.
