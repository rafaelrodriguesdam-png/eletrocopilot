# Fase 18.1c - Exemplos, notificacoes e organizacao inicial

## Objetivo

Esta fase reorganiza a parte inicial da interface Streamlit sem redesenhar a
aplicacao e sem alterar motor de engenharia, calculos, JSON, CSV ou graficos.
O foco foi reduzir blocos visuais no topo, separar a demonstracao do fluxo
principal e substituir sucessos simples por notificacoes menos invasivas.

## Problema identificado

Antes desta fase, o usuario via muitos blocos antes de chegar ao cadastro de
ambientes: aviso principal, descricao do MVP, modo apresentacao, demonstracao
rapida, importacao JSON e somente depois o fluxo principal. Alem disso,
mensagens simples de sucesso apareciam como faixas grandes, competindo com
avisos tecnicos que precisam permanecer fixos.

## Nova organizacao

A ordem principal ficou mais direta:

1. Titulo, subtitulo e aviso tecnico preliminar.
2. Expander recolhido `O que este MVP faz`.
3. Importacao JSON local em expander recolhido, mantida antes dos widgets que
   ela preenche por restricao tecnica do `session_state` do Streamlit.
4. Cadastro e gestao de projeto na sidebar.
5. Cadastro de ambientes.
6. Gestao e cadastro unico de cargas especificas/TUE.
7. Exportacao JSON local.
8. Geracao de resultados.
9. Resultados, graficos, CSV, memorial, materiais e relatorio.
10. Expander recolhido `Exemplos e demonstracao`.

## Exemplos e demonstracao

A demonstracao residencial foi movida para uma area secundaria e recolhida por
padrao: `Exemplos e demonstracao`. Dentro dela ficam:

- roteiro curto de apresentacao;
- explicacao do exemplo residencial academico;
- botao `Carregar exemplo residencial`;
- aviso de que o carregamento substitui ambientes e cargas atuais;
- esclarecimento de que o exemplo nao ativa resultados automaticamente.

O exemplo continua usando o mesmo fluxo existente de DTOs, casos de uso e
motores. Nenhum calculo novo foi criado.

## Confirmacao antes de substituir dados

Quando nao ha ambientes cadastrados, o exemplo pode ser carregado diretamente.
Quando ja ha ambientes ou cargas, o primeiro clique apenas ativa uma
confirmacao pendente e mostra os botoes:

- `Confirmar carregamento`;
- `Cancelar`.

Cancelar preserva os dados atuais e limpa o estado pendente. Confirmar substitui
os dados pelo exemplo, limpa resultados antigos e tambem limpa o estado
pendente.

A convencao de estado criada foi uma unica chave:
`eletrocopilot_streamlit_demo_load_confirmation_pending`.

## Notificacoes

A versao instalada do Streamlit e 1.59.0 e possui `st.toast`. Por isso, sucessos
simples passaram a usar toast:

- ambiente adicionado;
- ambiente atualizado;
- ambiente removido;
- carga/TUE adicionada;
- carga/TUE atualizada;
- carga/TUE removida;
- projeto JSON importado com sucesso;
- exemplo residencial carregado;
- resultados gerados com sucesso.

Mensagens que exigem acao ou contexto continuam fixas:

- erros de validacao;
- JSON invalido;
- falhas na geracao de resultados;
- aviso de substituicao de dados;
- aviso tecnico preliminar;
- resultados desatualizados;
- bloqueio de condutores.

## Limitacoes do toast nativo

O `st.toast` e um recurso nativo do Streamlit. A fase nao implementou temporizador
customizado, JavaScript, CSS fragil ou botao de fechar proprio. A duracao e o
comportamento visual seguem a API nativa do Streamlit.

## Testes

Foram adicionados ou ajustados testes AppTest para cobrir:

- existencia da area `Exemplos e demonstracao`;
- carregamento direto do exemplo em projeto vazio;
- ausencia de geracao automatica de resultados;
- confirmacao antes de substituir dados existentes;
- cancelamento preservando dados;
- confirmacao substituindo dados e limpando estado pendente;
- uso de toast para sucessos simples;
- erros e avisos tecnicos permanecendo fixos;
- regressao de TUE, edicao, JSON, CSV e graficos.

## Limites da fase

Nao foram implementados PDF, IA, banco, login, deploy, disjuntores, queda de
tensao, DR, DPS, eletrodutos, cabos finais, planta visual, navegacao multipagina,
`st.data_editor`, Playwright ou novas regras normativas.
