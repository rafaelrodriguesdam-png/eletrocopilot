# Fase 24G — Integração E2E do balanceamento

## Objetivo

Proteger o fluxo integrado das Fases 24E e 24F na interface Streamlit, incluindo
a proposta de balanceamento, a decisão humana de aplicá-la e a atualização dos
resultados da sessão.

## Cobertura

Os AppTests exercitam:

- exibição da sugestão determinística;
- aplicação somente depois de confirmação explícita;
- cancelamento sem alteração do plano;
- rejeição da proposta quando o estado de origem ficou desatualizado;
- invalidação dos resultados após aplicação;
- regeneração dos resultados pelo fluxo normal.

A fixture de integração usa tensões de 127/220 V compatíveis com o sistema de
alimentação declarado.

## Contratos preservados

- A sugestão da 24E pontua o plano completo: circuitos não móveis permanecem
  como base fixa, e uma ligação 2F contribui para as duas fases envolvidas.
- A busca exata cobre até 12 circuitos elegíveis e é ótima para a função
  objetivo implementada; acima desse limite, a heurística é determinística e
  não garante ótimo global.
- A prévia antes/depois vem da camada técnica. A interface não recalcula os
  valores e identifica a soma por fase como soma das magnitudes estimadas, sem
  tratá-la como soma fasorial ou corrente resultante.
- Aplicar exige confirmação, altera o plano somente na sessão e invalida os
  resultados antigos. O JSON continua sendo salvo por exportação explícita.
- Corrente trifásica, seleção final de condutores, proteções e queda de tensão
  continuam fora do escopo.

## Evidência

A implementação está na [PR #49](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/49),
no commit `ff34366685e8351c6ea951f36374f1dafb983dd9`. A CI #128, tentativa 4,
concluiu com sucesso para esse commit: Black, Ruff, MyPy, suíte de testes e
MkDocs estrito. A PR permanece aberta; a CI precisa ser executada novamente
para qualquer commit posterior.
