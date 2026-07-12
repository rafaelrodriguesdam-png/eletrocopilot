# Fase 18.1b - Clareza e segurança do modo de edição

## Objetivo

Esta fase corrige uma ambiguidade de UX da interface Streamlit: ao editar um
ambiente ou uma carga específica/TUE, a tela ainda parecia muito próxima do
fluxo de cadastro. Isso podia fazer o usuário confundir `Adicionar` com
`Salvar alterações` e aumentar o risco de duplicação.

A fase não altera o motor de engenharia, regras normativas, cálculos, JSON,
CSV, gráficos, memorial, lista de materiais ou relatório consolidado.

## Convenção de estado

O modo de edição passou a usar uma única chave de `session_state`:

`eletrocopilot_streamlit_edit_target`

Ela guarda apenas um alvo ativo por vez:

- `("environment", indice_do_ambiente, None)` para ambiente.
- `("load", indice_do_ambiente, indice_da_carga)` para carga específica/TUE.

Essa convenção substitui estados separados de ambiente e carga, evitando
combinações contraditórias, como um ambiente e uma TUE em edição ao mesmo
tempo.

## Identificação dos itens editados

Ambientes continuam identificados pelo índice na lista atual de ambientes em
`session_state`.

Cargas específicas/TUEs continuam identificadas pelo par:

- índice do ambiente;
- índice da carga dentro daquele ambiente.

Não foram adicionados UUIDs, IDs persistentes nem nova versão de schema JSON
nesta fase.

## Comportamento visual

Ao editar ambiente, a interface exibe:

`Modo edição ativo - Ambiente: <nome>`

Ao editar carga específica/TUE, a interface exibe:

`Modo edição ativo - Carga específica/TUE: <nome>`

Também é exibido o ambiente associado à carga:

`Ambiente: <nome do ambiente>`

O botão principal do formulário de edição usa `Salvar alterações`. O botão de
saída usa `Cancelar edição`.

## Salvar e cancelar

Salvar ambiente substitui o ambiente selecionado na lista existente, preservando
as cargas vinculadas a ele e encerrando o modo de edição.

Cancelar ambiente descarta os valores digitados no formulário e preserva os
dados originais.

Salvar a edição de uma carga substitui apenas a carga selecionada. A quantidade
total de cargas não aumenta.

Cancelar carga descarta os valores digitados e preserva a carga original.

## Ações conflitantes

Enquanto existe uma edição ativa, a interface bloqueia apenas ações que poderiam
gerar conflito:

- iniciar edição de outro ambiente;
- remover ambiente;
- adicionar nova carga;
- iniciar edição de outra carga;
- remover carga.

As listas continuam visíveis para manter contexto. A geração de resultados
continua disponível fora do fluxo de edição e segue usando somente os dados
salvos.

## Testes adicionados

Foram adicionados testes AppTest para verificar:

- entrada em edição de ambiente;
- banner de edição de ambiente;
- campos preenchidos;
- salvamento de ambiente sem duplicação;
- cancelamento de ambiente sem alteração;
- entrada em edição de carga;
- banner de edição de carga com ambiente associado;
- salvamento de carga sem duplicação;
- cancelamento de carga sem alteração;
- apenas um modo de edição ativo;
- bloqueio de ações conflitantes;
- sequência de salvar, editar novamente, cancelar, remover, adicionar e gerar
  resultados.

Testes existentes de TUE, JSON, CSV, gráficos, demonstração e geração de
resultados continuam cobrindo a regressão das funcionalidades já entregues.

## Limites da fase

Não foram implementados:

- reorganização completa da página;
- `st.data_editor`;
- confirmação complexa de remoção;
- modal;
- `st.toast`;
- IDs persistentes;
- nova versão do schema JSON;
- PDF;
- IA;
- banco;
- deploy;
- cálculo elétrico novo.
