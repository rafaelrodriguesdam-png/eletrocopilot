# Fase 24D-5 — Regressões finais e encerramento da Fase 24D

A Fase 24D-5 encerra o ciclo de balanceamento manual e descritivo iniciado na
24D-1.

Esta subfase não introduz nova regra elétrica nem nova funcionalidade de
produção. O foco é consolidar regressões de integração, verificar invariantes
arquiteturais e registrar o encerramento da Fase 24D.

## Regressões finais

Foram adicionadas regressões de interface para garantir que:

- remover o plano manual remove também a apresentação das métricas de
  balanceamento;
- um plano de ligações desatualizado não continua exibindo métricas antigas
  como se fossem o estado técnico atual;
- um plano parcial pode manter circuitos explicitamente associados em F1 e F2
  enquanto os demais permanecem pendentes;
- as duas fases carregadas continuam representadas nas métricas;
- circuitos sem ligação continuam explícitos como pendentes;
- nenhuma associação é criada automaticamente para completar o plano.

As regressões complementam os testes já existentes das Fases 24D-1 a 24D-4
para precisão Decimal, agregação por fase, métricas descritivas, estado
reproduzível, mudança manual de fase, planos parciais, bloqueio 3F e
apresentação via Streamlit.

## Invariantes preservados

O encerramento confirma que:

- a decisão de fase continua manual;
- a camada de apresentação não implementa regra elétrica;
- métricas são derivadas das correntes calculadas pelo motor;
- o fluxo da 24D-3 continua sendo a origem integrada de correntes, agregação e
  métricas;
- o estado reproduzível continua vinculado aos dados técnicos de entrada e ao
  plano manual;
- resultados derivados não são persistidos no JSON;
- não foi criado fingerprint ou digest paralelo para as métricas;
- planos parciais permanecem explícitos;
- plano desatualizado não é reaproveitado silenciosamente;
- a Fase 24D não introduz sugestão automática.

## Escopo concluído

A Fase 24D passa a fornecer:

1. agregação descritiva das correntes por fase;
2. métricas absolutas de desequilíbrio;
3. integração das métricas ao mesmo estado técnico reproduzível;
4. apresentação e interação para comparação manual de fases;
5. regressões finais de consistência e encerramento.

## O que a Fase 24D não faz

A Fase 24D não:

- calcula percentual normativo de desequilíbrio;
- define limite aceitável;
- classifica o resultado como adequado ou inadequado;
- recomenda uma fase;
- sugere movimentação de circuito;
- executa balanceamento automático;
- seleciona condutores ou proteção;
- calcula queda de tensão;
- altera o schema de persistência para armazenar métricas derivadas.

A sugestão automática determinística continua pertencendo à Fase 24E.

## Decisão sobre UX e frontend

A validação manual da 24D-4 e o feedback de usuários evidenciaram um problema
separado do motor de engenharia: a arquitetura de informação da interface atual
está densa, possui rolagem excessiva e mistura ações principais com informações
técnicas e de auditoria.

Esse problema não foi misturado à Fase 24D.

Antes da Fase 24E será executada uma fase dedicada de UX/frontend, denominada
**Fase 24UX**.

A 24UX não parte de uma tecnologia previamente escolhida. Ela deverá comparar,
com critérios objetivos:

- reorganização multipágina do Streamlit;
- uma alternativa Python-first de frontend, tendo NiceGUI como candidato
  inicial;
- clareza para usuários;
- quantidade de rolagem e interações;
- testabilidade;
- manutenção por desenvolvedor solo;
- reaproveitamento dos contratos atuais;
- custo e risco de migração.

A decisão final de frontend deverá ser registrada de forma explícita após essa
comparação.

## Encerramento

Com esta subfase, a **Fase 24D está concluída**.

A sequência planejada passa a ser:

**24D concluída → 24UX → 24E.**
