# Fase 24UX-1a — Decomposição de estado sem mudança funcional

## Objetivo

Reduzir responsabilidades concentradas em `presentation/streamlit/app.py`
por meio da extração incremental de gerenciamento de estado, preservando
o comportamento existente da interface.

Esta subfase não altera a arquitetura da informação visível, não cria páginas
novas e não introduz outro framework de frontend.

## Base

A implementação parte do baseline definido na Fase 24UX-0.

O diagnóstico anterior identificou concentração de:

- renderização;
- gerenciamento de `st.session_state`;
- ações de edição;
- mensagens transitórias;
- coleção de ambientes;
- importação e restauração de dados;
- estado de resultados e circuitos

dentro de `app.py`.

A 24UX-1a atua somente em uma parcela pequena desse problema.

## Escopo implementado

Foram extraídos três grupos de estado.

### Estado de edição

Novo módulo:

`presentation/streamlit/state/editing.py`

Responsabilidades:

- inicialização do alvo de edição;
- remoção de chaves legadas;
- seleção de ambiente em edição;
- seleção de carga em edição;
- validação de alvo de edição;
- limpeza de estado inválido ou obsoleto;
- controle de índices dependentes de coleções.

As strings das chaves existentes foram preservadas.

`app.py` mantém adaptadores finos para preservar as assinaturas internas
já utilizadas pelo restante da apresentação.

### Mensagens flash

Novo módulo:

`presentation/streamlit/state/flash.py`

Responsabilidades:

- armazenar uma mensagem transitória;
- consumir a mensagem no ciclo seguinte.

A decisão de apresentação permanece em `app.py`.

Portanto, operações como:

- `toast`;
- `warning`;
- `error`;
- `info`

continuam sendo responsabilidade da camada de renderização.

### Coleção de ambientes

Novo módulo:

`presentation/streamlit/state/environments.py`

Responsabilidades:

- inicializar a coleção de ambientes;
- recuperar a coleção mutável atual;
- substituir o conteúdo preservando identidade quando necessário;
- armazenar uma nova coleção ao carregar projeto, demo ou JSON.

A limpeza da confirmação de carregamento de demo permanece fora desse módulo.

## O que permaneceu em app.py

Não foram extraídos nesta subfase:

- estado do sistema de alimentação;
- estado dos editores de alimentação;
- estado de resultado calculado;
- assinatura do resultado;
- plano de ligações dos circuitos;
- estado do editor de ligações;
- importação e exportação JSON;
- estado de demo;
- renderização de mensagens;
- widgets;
- navegação.

Esses pontos não devem ser movidos automaticamente apenas porque utilizam
`st.session_state`.

## Compatibilidade

A decomposição preserva:

- as chaves existentes de sessão;
- os fluxos de edição;
- o comportamento de rerun;
- carregamento de demo;
- importação JSON;
- identidade da lista de ambientes quando necessária;
- substituição por nova coleção no carregamento de projeto;
- comportamento visual da interface.

Não há migração de dados de sessão.

## Testes adicionados

Foram adicionados testes focados para:

- inicialização e limpeza do estado de edição;
- edição de ambiente;
- edição de carga;
- alvos inválidos;
- índices fora da faixa;
- armazenamento e consumo de mensagens flash;
- substituição de mensagens flash;
- inicialização da coleção de ambientes;
- preservação de coleção existente;
- criação automática da coleção;
- preservação de identidade na substituição;
- criação de nova coleção no carregamento.

Os testes de regressão existentes de `session_state` continuam sendo a
proteção de integração da interface real via Streamlit AppTest.

## Falhas detectadas durante a implementação

Os testes de regressão detectaram duas integrações incompletas durante a
extração:

1. os novos helpers inicialmente exigiam `session_state` explicitamente,
   enquanto `app.py` ainda utilizava as assinaturas antigas;
2. uma referência direta à antiga chave da coleção de ambientes permaneceu
   no fluxo de carregamento de projeto.

Ambos os problemas foram corrigidos antes de qualquer commit.

Isso reforça a utilidade dos testes existentes como proteção da refatoração.

## Invariantes arquiteturais

A 24UX-1a mantém:

- nenhuma regra elétrica na apresentação;
- nenhum cálculo de engenharia dentro dos módulos de estado;
- nenhuma dependência de `domain` ou `engineering` em relação ao frontend;
- nenhuma sugestão automática de balanceamento;
- nenhuma alteração da persistência editável;
- nenhuma alteração dos fingerprints ou digests existentes;
- nenhuma migração de framework.

## Limite deliberado da subfase

A decomposição para nesta etapa após `editing`, `flash` e `environments`.

Não serão incluídos no mesmo PR refactors de:

- alimentação;
- JSON;
- resultados;
- circuitos;
- navegação;
- multipágina.

Essa limitação mantém o diff auditável e reduz o risco de mudança funcional.

## Próxima etapa

A próxima subfase é a **24UX-1b — reorganização Streamlit multipágina**.

Ela utilizará a separação iniciada nesta etapa para reorganizar a arquitetura
da informação sem alterar o motor técnico do EletroCopilot.
