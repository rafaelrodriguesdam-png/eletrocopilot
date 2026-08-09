# Fase 24A-3 — Interface visual do sistema de alimentação

## Objetivo

Tornar visível no Streamlit o sistema de alimentação residencial já modelado
nas Fases 24A-1, 24A-2A e 24A-2B, sem criar ligação de circuitos, balanceamento
de fases ou novas regras elétricas.

## Interface

A barra lateral passa a oferecer um editor explícito para:

- Fase 1, Fase 2 e Fase 3 disponíveis;
- disponibilidade de neutro;
- tensão fase-neutro;
- tensão fase-fase.

Alterar os widgets não modifica imediatamente o projeto. O usuário precisa
clicar em **Salvar**. Isso evita que uma edição
incompleta entre silenciosamente no cálculo ou na exportação.

Também existe a ação **Remover**, que volta o projeto ao
estado de alimentação não declarada.

## Ausência de inferência

Um projeto novo continua começando com `sistema_alimentacao = None`.

O EletroCopilot não escolhe automaticamente:

- quantidade de fases;
- presença de neutro;
- tensão fase-neutro;
- tensão fase-fase;
- padrão de concessionária.

Dados salvos manualmente recebem origem `declarada_usuario`.

## Validação

O editor reutiliza a validação estrutural existente no `flow`.

Antes de salvar, são verificados:

- uma a três fases;
- ausência de fases duplicadas;
- coerência entre neutro e tensão fase-neutro;
- necessidade de tensão fase-fase para duas ou três fases;
- compatibilidade da tensão padrão transitória com as tensões declaradas.

Nenhum valor inválido é gravado no `session_state` oficial da alimentação.

## Resumo visível

A tela principal apresenta um cartão com:

- fases disponíveis;
- neutro;
- tensão F-N;
- tensão F-F;
- origem dos dados.

Quando a alimentação não existe, o cartão mostra **Não declarada** e deixa
explícito que nenhuma fase ou tensão foi presumida.

## Exemplo acadêmico

O exemplo residencial de demonstração passa a declarar dados fictícios:

- F1 e F2;
- neutro disponível;
- 127 V fase-neutro;
- 220 V fase-fase;
- origem `exemplo_academico`.

Esses valores servem somente para demonstração do fluxo. Eles não representam
seleção automática de fornecimento nem regra de concessionária.

## Frescor dos resultados

O sistema de alimentação já participa da assinatura de entrada. Por isso,
salvar uma alteração ou remover a alimentação após gerar resultados muda o
estado para **Desatualizados** e oculta as saídas derivadas antigas até uma nova
geração.

## Escopo preservado

A Fase 24A-3 não altera:

- previsão de cargas;
- divisão lógica de circuitos;
- cálculo atual de corrente;
- JSON `1.1` ou seus schemas;
- fingerprint e proveniência;
- ruleset;
- regras normativas;
- ligação fase-neutro ou fase-fase de cada circuito;
- seleção ou balanceamento automático de fases;
- condutores finais;
- disjuntores, DR, DPS ou queda de tensão;
- PDF, IA, banco de dados ou autenticação.

## Próxima etapa

A Fase 24B poderá começar a representar a ligação de cada circuito ao sistema de
alimentação já declarado. Isso é diferente de balanceamento automático, que
permanece em fase posterior.
