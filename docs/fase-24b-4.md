# Fase 24B-4 — Interface manual de ligação dos circuitos

## Objetivo

Disponibilizar na interface Streamlit a declaração manual da ligação estrutural
dos circuitos ao sistema de alimentação já modelado nas Fases 24A e 24B.

A interface consome os contratos existentes do domínio e da engenharia. Ela não
introduz regras novas de dimensionamento elétrico e não escolhe fases
automaticamente.

## Contexto

As fases anteriores estabeleceram:

- o `SistemaAlimentacao`;
- o contrato imutável `LigacaoCircuito`;
- o `PlanoLigacoesCircuitos`;
- assinaturas determinísticas da divisão e da topologia da alimentação;
- detecção de obsolescência do plano;
- estado reproduzível separado do fingerprint de cálculo.

A Fase 24B-4 torna esses contratos utilizáveis na interface.

## Adaptador da apresentação

O módulo:

`src/eletrocopilot/presentation/streamlit/circuit_connections.py`

mantém a lógica específica da apresentação fora do `app.py`.

Ele oferece:

- enumeração das ligações estruturalmente disponíveis para o sistema declarado;
- formatação compacta das ligações para a interface;
- construção de um plano a partir de escolhas explícitas do usuário;
- suporte a plano parcial;
- estado de apresentação do plano:
  - `Não definido`;
  - `Atualizado`;
  - `Desatualizado`.

A validação efetiva da ligação e do plano continua delegada ao domínio e à
engenharia.

## Escolha manual

Nenhuma ligação é pré-selecionada.

Para cada circuito, a interface apresenta `Não definida` como estado inicial e
somente as combinações estruturalmente compatíveis com o sistema de
alimentação declarado.

Exemplos para uma alimentação bifásica com neutro:

- `F1 + N`;
- `F2 + N`;
- `F1 + F2`;
- `F1 + F2 + N`.

A presença de uma opção na interface não significa recomendação técnica,
balanceamento ou escolha automática.

## Plano parcial

O usuário pode definir ligações somente para parte dos circuitos.

Circuitos mantidos como `Não definida` não recebem uma fase automaticamente.

Se nenhuma ligação for definida, nenhum `PlanoLigacoesCircuitos` é criado.

## Estado temporário da interface

Nesta fase, o plano é armazenado somente no `session_state` do Streamlit.

Isso é deliberado.

A Fase 24B-4 não altera:

- schema JSON;
- importação JSON;
- exportação JSON;
- persistência pública do projeto.

A persistência e o versionamento do plano permanecem reservados à Fase 24B-5.

## Frescor e obsolescência

A interface utiliza a mesma identidade determinística definida no core.

Uma mudança apenas nas tensões declaradas não invalida uma escolha estrutural
de fases que continua representando o mesmo circuito sob a mesma topologia.

Mudanças na topologia da alimentação ou na identidade da divisão podem tornar
o plano `Desatualizado`.

Quando isso acontece, a interface:

- mantém o plano antigo visível;
- não o reaproveita silenciosamente;
- bloqueia sua edição como se ainda fosse atual;
- exige descarte explícito pelo usuário.

## Troca de projeto

Carregar outro projeto completo limpa o plano temporário da sessão.

Gerar novamente os resultados do mesmo projeto limpa apenas os estados
transitórios dos widgets. O plano salvo permanece disponível para que o core
determine se continua atual ou se ficou obsoleto.

## Corrente exibida

A ligação manual não altera nesta fase a corrente mostrada na tabela de
circuitos.

A tensão e a corrente continuam sendo resultados do motor de cálculo existente.

O cálculo conforme o tipo de ligação pertence à Fase 24C.

## Fora do escopo

A Fase 24B-4 não implementa:

- escolha automática de fases;
- sugestão automática de ligação;
- balanceamento manual assistido;
- balanceamento automático;
- corrente calculada conforme a ligação;
- número de polos de proteção;
- seleção final de disjuntores;
- dimensionamento final de condutores;
- queda de tensão associada à ligação;
- persistência JSON do plano;
- novas regras normativas.

## Testes

A cobertura específica inclui:

- opções estruturais conforme a alimentação;
- ausência de seleção automática;
- labels de ligação;
- plano parcial;
- ausência de plano quando nenhuma ligação é escolhida;
- rejeição de IDs de circuitos inexistentes;
- rejeição de duplicidade;
- delegação da incompatibilidade ao core;
- imutabilidade do contrato de apresentação;
- estado `Não definido`;
- estado `Atualizado`;
- estado `Desatualizado`;
- preservação do plano em mudança apenas de tensão;
- obsolescência após mudança de topologia;
- descarte explícito do plano obsoleto;
- remoção manual do plano;
- bloqueio quando não existe sistema de alimentação;
- regressões da interface de alimentação;
- regressões de apresentação.

## Resultado

A Fase 24B-4 entrega uma interface manual e auditável para ligar circuitos às
fases disponíveis sem introduzir decisões automáticas de engenharia.

A capacidade de ligação dos circuitos permanece parcial no projeto porque a
persistência do plano e os cálculos dependentes da ligação ainda não estão
implementados.

## Próxima etapa

A Fase 24B-5 deve tratar persistência e versionamento do plano de ligações.

A Fase 24C permanece responsável pelo cálculo elétrico conforme o tipo de
ligação.