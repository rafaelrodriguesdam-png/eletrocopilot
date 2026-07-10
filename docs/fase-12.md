# Fase 12 - Interface Streamlit MVP

## Objetivo

Criar uma interface Streamlit simples para demonstrar o fluxo principal do
EletroCopilot, usando apenas casos de uso e motores deterministicos ja existentes.

Esta fase nao implementa PDF, IA, banco de dados, login, autenticacao, SaaS,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica, novas regras normativas ou selecao final de cabos.

## Estrutura criada

A interface foi separada em duas partes:

- `presentation/streamlit/flow.py`: orquestracao testavel do fluxo MVP;
- `presentation/streamlit/app.py`: interface visual Streamlit;
- `streamlit_app.py`: ponto de entrada para execucao local.

Essa separacao permite testar a montagem de DTOs e a execucao do fluxo sem
depender da execucao visual do Streamlit.

## Fluxo executado

A interface coleta:

- nome do projeto;
- tensao padrao;
- ambientes;
- area e perimetro;
- TUE ou carga especifica opcional;
- criterios preliminares de condutores apenas para rastreabilidade.

Depois chama o fluxo deterministico ja existente:

- criacao do projeto residencial;
- previsao de carga;
- divisao logica de circuitos;
- corrente por circuito;
- preparacao de condutores;
- bloqueio de condutores sem dados oficiais/licenciados;
- memorial inicial;
- lista de materiais inicial;
- pacote consolidado de relatorios.

## Saidas exibidas

A interface exibe:

- resumo do projeto;
- ambientes cadastrados;
- previsao de iluminacao;
- previsao de TUG;
- TUE e cargas especificas;
- divisao logica de circuitos;
- corrente por circuito;
- status dos condutores bloqueados;
- memorial em Markdown;
- lista de materiais em Markdown;
- relatorio consolidado em Markdown.

## Avisos obrigatorios

A interface informa que:

- o projeto e um MVP academico;
- o EletroCopilot e um copiloto tecnico;
- validacao profissional continua obrigatoria;
- a NBR 5410 completa nao esta implementada;
- condutores seguem bloqueados sem dados oficiais/licenciados;
- disjuntores e queda de tensao ainda nao foram implementados;
- PDF, IA, banco e login nao foram implementados.

## Como executar localmente

Use:

```bash
uv run streamlit run streamlit_app.py
```

A aplicacao usa `st.session_state` para manter dados durante a sessao local.
Nenhum dado e salvo em banco.

## Testes

Foram adicionados testes para:

- conversao dos dados da interface para DTOs;
- execucao do fluxo MVP completo pela orquestracao da camada Streamlit;
- garantia de que a camada Streamlit nao duplica formulas normativas;
- garantia de que a camada Streamlit nao depende de IA, banco, PDF, login,
  disjuntores ou queda de tensao.

## Revisao posterior

A Fase 12.5 reforca validacoes de entrada e mensagens da interface, mantendo a
mesma separacao arquitetural: Streamlit coleta dados, `flow.py` orquestra o
fluxo testavel e o motor de engenharia executa os calculos deterministicos ja
implementados.

A Fase 12.6 revisa linguagem visual, labels exibidos ao usuario e checklist
manual de QA, sem criar novas regras de engenharia.

## Limitacoes

- Interface apenas demonstrativa.
- Sem autenticacao.
- Sem persistencia.
- Sem PDF.
- Sem IA.
- Sem dimensionamento de disjuntores.
- Sem calculo de queda de tensao.
- Sem selecao final de cabos.
- Sem planta, diagrama unifilar, DR, DPS ou eletrodutos.

## Proxima etapa recomendada

A proxima etapa pode revisar usabilidade e validacoes da interface, ainda sem
adicionar novas regras de engenharia. PDF, IA, banco, login, protecoes e queda
de tensao devem continuar separados ate aprovacao explicita.
