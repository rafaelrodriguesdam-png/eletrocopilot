# Fase 24D-2 — Métricas descritivas de desequilíbrio entre fases

Esta subfase calcula métricas puramente descritivas a partir do
`PhaseCurrentAggregationResult` já produzido pela Fase 24D-1.

Ela não recebe novamente circuitos, plano de ligações ou sistema de alimentação
e não recalcula correntes.

## Métricas

Para as fases presentes no resultado agregado, são produzidos:

- corrente mínima;
- corrente máxima;
- amplitude absoluta entre maior e menor corrente;
- todas as fases empatadas na corrente mínima;
- todas as fases empatadas na corrente máxima;
- diferenças absolutas de corrente entre cada par de fases;
- preservação explícita dos circuitos pendentes.

As diferenças entre pares seguem ordem determinística:

- F1-F2;
- F1-F3;
- F2-F3.

Somente pares formados por fases realmente presentes no resultado são
produzidos.

Com apenas uma fase, a corrente mínima e máxima são iguais, a amplitude é
`0 A`, a fase aparece simultaneamente como mínima e máxima e não existem
diferenças entre pares.

Empates não são resolvidos arbitrariamente. Todas as fases que compartilham
o mesmo mínimo ou máximo permanecem explicitamente representadas.

## Planos parciais

A presença de `circuitos_pendentes` não impede o cálculo das métricas.

O resultado descreve somente o estado conhecido das correntes já agregadas e
preserva integralmente as pendências recebidas da 24D-1.

Nenhuma fase ou corrente é inferida para circuitos ainda pendentes.

## Precisão

O cálculo permanece baseado em `Decimal`, sem uso de `float`.

As subtrações usam contexto Decimal local com precisão suficiente para preservar
diferenças entre ordens de magnitude muito distintas, sem modificar o contexto
Decimal global do processo.

Não é aplicado arredondamento visual dentro do motor.

## Natureza não normativa

Estas métricas são aritméticas e descritivas.

Elas não:

- estabelecem limite aceitável de desequilíbrio;
- classificam o projeto como adequado ou inadequado;
- representam percentual normativo;
- alegam conformidade com a ABNT NBR 5410;
- movem circuitos entre fases;
- escolhem fases;
- sugerem balanceamento.

A Fase 24D permanece dedicada ao balanceamento manual. Sugestões automáticas
determinísticas continuam reservadas para a Fase 24E.

## Evolução

Após a 24D-2 permanecem planejadas:

- **24D-3:** integração reproduzível das métricas ao fluxo técnico — implementada;
- **24D-4:** apresentação e interação para balanceamento manual;
- **24D-5:** regressões finais e encerramento da Fase 24D.

Nenhuma dessas etapas autoriza sugestão automática de fase.
