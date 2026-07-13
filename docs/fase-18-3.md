# Fase 18.3 - Navegacao, estados vazios e resultados desatualizados

## Objetivo

A Fase 18.3 melhora a orientacao da interface Streamlit sem criar novas regras
de engenharia. O foco foi deixar claro em que ponto o usuario esta no fluxo:
sem ambientes, com entradas cadastradas, com resultados atualizados ou com
resultados desatualizados apos alguma mudanca de entrada.

## O que foi alterado

- Adicionado um resumo compacto do projeto no topo da tela.
- O resumo mostra quantidade de ambientes, quantidade real de TUE/cargas
  especificas e estado dos resultados.
- Criada assinatura deterministica dos dados de entrada.
- A assinatura salva na geracao de resultados e comparada com a entrada atual.
- Quando a entrada muda, o resultado passa para `Desatualizados`.
- Saidas derivadas antigas ficam ocultas enquanto os resultados estao
  desatualizados.
- JSON continua disponivel porque exporta somente dados de entrada atuais.
- Importacao JSON valida e exemplo residencial limpam resultados antigos.
- Importacao JSON invalida preserva estado, assinatura e resultados anteriores.

## Estados suportados

- `Nao gerados`: ainda nao existe resultado para os dados atuais.
- `Atualizados`: os resultados correspondem a assinatura atual de entrada.
- `Desatualizados`: existe resultado antigo, mas os dados foram alterados desde a
  ultima geracao.

## Entradas consideradas na assinatura

- Nome do projeto.
- Tensao padrao.
- Criterios de condutores registrados para rastreabilidade.
- Ambientes, incluindo nome, tipo, area e perimetro.
- Cargas especificas/TUE, incluindo nome, tipo, potencia, quantidade e tensao
  informada.

A assinatura nao inclui relatorios renderizados, CSV, graficos, toasts, estados
de edicao, upload JSON, data/hora ou qualquer saida derivada.

A ordem atual dos ambientes e das cargas faz parte da assinatura. Se a interface
passar a permitir reordenacao no futuro, essa decisao deve ser revisada e
testada explicitamente.

Todo novo campo de entrada que afete resultados deve integrar a assinatura
deterministica e possuir teste de invalidacao.

## Estados vazios

A interface agora apresenta mensagens especificas para:

- ausencia de ambientes;
- ausencia de TUE/cargas especificas;
- resultados ainda nao gerados;
- graficos ainda indisponiveis;
- exportacoes CSV ainda indisponiveis.

## Testes adicionados

- Testes puros para assinatura deterministica, contagem de cargas e estados de
  resultado.
- Testes AppTest para resumo, estados vazios, invalidacao por mudancas de
  entrada, bloqueio de saidas antigas, JSON valido/invalido e exemplo
  residencial.
- Testes AppTest diretos para edicao/remocao de ambientes e TUE/cargas
  especificas apos a geracao dos resultados.
- Teste AppTest direto para importacao de JSON valido apos resultados gerados,
  garantindo limpeza de resultado e assinatura.
- Regressao para manter edicao, cancelamento, remocao e multiplas TUEs
  funcionando.

## Limites da fase

Esta fase nao implementa PDF, IA, banco de dados, login, deploy, disjuntores,
queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta eletrica,
selecao final de cabos ou novas regras normativas.
