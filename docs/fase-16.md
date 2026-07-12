# Fase 16 - Exportacao CSV simples

## Objetivo

A Fase 16 adiciona exportacao CSV simples dos dados tabulares que o
EletroCopilot ja calcula e exibe na interface Streamlit. A fase nao cria novos
calculos eletricos e nao altera o motor de engenharia.

## Diferenca entre JSON e CSV

O JSON local continua sendo o formato de salvar e carregar projeto. Ele guarda
dados de entrada, como nome do projeto, tensao, ambientes, cargas especificas e
criterios de condutores para rastreabilidade.

CSV e apenas uma saida tabular para conferencia, revisao e uso em planilhas. Ele
nao deve ser usado como arquivo de projeto, nao substitui memorial tecnico e nao
representa lista definitiva de compra.

## CSVs disponiveis

- `quadro-cargas.csv`: previsao de carga por ambiente, incluindo iluminacao,
  TUG, TUE/equipamentos e total.
- `circuitos.csv`: circuitos logicos sugeridos, ambientes atendidos, cargas
  associadas, potencia total e justificativa tecnica.
- `correntes.csv`: corrente aparente ja calculada por circuito, tensao usada e
  origem da tensao.
- `materiais-preliminares.csv`: itens preliminares estruturados da lista de
  materiais, observacoes de condutores bloqueados e itens pendentes.

Os arquivos usam separador `;` para melhor compatibilidade com planilhas em
ambiente pt-BR e sao emitidos em UTF-8 com BOM para preservar acentos.

## Decisoes tecnicas

- Os exportadores ficam em `presentation/streamlit/csv_export.py`.
- A interface apenas cria botoes de download depois que existem resultados.
- Os CSVs consomem `StreamlitFlowResult` ja gerado pelo fluxo deterministico.
- Nenhum exportador recalcula iluminacao, TUG, TUE, circuitos, correntes ou
  materiais.
- O CSV de materiais nao exporta textos longos de limitacoes para evitar levar
  termos fora do objetivo tabular, como PDF, para a planilha.

## Limites da fase

CSV nao e banco de dados, nao e Excel `.xlsx`, nao e PDF e nao e memorial de
calculo. Os arquivos nao salvam projeto, nao carregam projeto e nao devem conter
norma, tabela normativa, senha, token ou dado sensivel.

Nao foram implementados Excel, PDF, graficos, IA, banco de dados, login,
deploy, Docker, FastAPI, marketplace, conexao com fornecedores, orcamento
automatico, planta visual, pontos editaveis de tomadas/lampadas, dados
normativos reais/licenciados, disjuntores, queda de tensao, DR, DPS, eletrodutos,
planta eletrica, diagrama unifilar, selecao final de cabos ou calculos eletricos
novos.

Ideias inspiradas em ferramentas visuais e comerciais podem ser avaliadas em
fases futuras, mas nao fazem parte desta entrega CSV.
