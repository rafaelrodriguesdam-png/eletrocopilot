# Fase 24G — Reconciliação do balanceamento com a G7

## Problema e comportamento

O balanceador da main anterior a esta entrega pontuava apenas os circuitos
monofásicos móveis. Os totais descritivos do projeto também incluem os
circuitos fixos, como ligações 2F. Ignorá-los podia produzir uma proposta ótima
para o subconjunto móvel, mas inadequada ao objetivo do plano completo.

A sugestão agora inclui a base fixa no score de referência, no score proposto
e nos totais por fase. Somente os circuitos monofásicos elegíveis são movidos.
Uma ligação 2F fixa contribui às duas fases, como no agregador existente.

A interface recebe uma comparação antes/depois pronta do motor. Quando a
referência manual não existe, não apresenta valores anteriores inventados.
Os valores são soma das magnitudes estimadas dos circuitos, sem interpretação
fasorial ou alegação normativa. Até 12 circuitos elegíveis, a busca permanece
exata; acima desse limite, a heurística é determinística e não garante ótimo global.

## Compatibilidade

A reconciliação parte da main `16139c647baab57523c33324cde694a386f55a9a`,
preservando a G7. A PR #49 foi usada como referência de implementação;
seus documentos antigos não substituíram as decisões atuais do produto.

- JSON 1.4 e schemas históricos permanecem iguais à base.
- Pontos TUG declarados, justificativa de analogia e reconciliação legada
  preservam seus contratos e bloqueios.
- Aplicar depende de confirmação humana e valida os digests do estado/plano.
- Cancelar ou rejeitar estado desatualizado preserva as entradas.
- A aplicação válida invalida os resultados; gerar novamente continua sendo
  necessário. Não há gravação automática de resultados derivados no JSON.
- As associações fixas, inclusive 2F, permanecem no plano aplicado.

## Evidências

O teste integrado com base fixa 2F foi executado antes da alteração e falhou
no score da referência: o agregador indicava 32/15/0 A, enquanto o balanceador
pontuava somente o subconjunto móvel. A correção faz o score coincidir com
o plano completo. Um oracle independente verifica o resultado da busca exata;
o agregador técnico confere os totais após aplicação e recálculo.

AppTests cobrem confirmação, cancelamento, rejeição de stale, invalidação e
regeneração na página Circuitos e fases e no caminho de compatibilidade da
Visão geral. Um caso adicional cobre circuito fixo 2F e preservação dos pontos
de TUG e da justificativa de analogia após aplicação e regeneração.

O contrato, o mapa requisito/teste e os resultados da validação estão em
`openspec/changes/reconcile-phase-balance-main/`.

## Integração e QA — 26/10/2026

- [PR #53](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/53)
  integrada por fast-forward no commit
  `7e12b01aed05097bafdcf33f0fdb5453ce2390ea`; CI pós-integração #172 aprovada.
- [PR #54](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/54)
  integrada no commit `5700d8e56513574dc2e50d1e057c934b2d195131`, esclarecendo
  nos avisos que a sugestão exige confirmação. A
  [CI #174](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/40421711521)
  aprovou 1.450 testes, sem testes ignorados, além de importação, Black, Ruff,
  MyPy e MkDocs estrito.
- PR #49 encerrada sem merge, substituída pela reconciliação da PR #53.

No teste manual acompanhado na beta principal, o plano inicial apresentava
33,57 / 15,00 / 0,00 A. Após confirmação da sugestão e nova geração,
apresentou 15,79 / 15,79 / 17,00 A, com amplitude de 1,21 A. A ligação fixa
F1 + F2 foi preservada. A próxima comparação não encontrou melhoria, como
esperado para aquele cenário. Essas observações não identificam por si só
o SHA exato implantado.

Uma sessão adicional confirmou o novo aviso principal e a geração de
resultados com uma sala fictícia. A mensagem junto às métricas por fase não
foi conferida nessa sessão: os controles de alimentação não responderam no
navegador de teste. Isso não comprova defeito do aplicativo. A mensagem tem
cobertura automatizada.

Cancelamento, rejeição de proposta desatualizada e reimportação do plano
aplicado não foram demonstrados nas capturas do teste manual acompanhado;
não são registrados aqui como aceite visual. As evidências automatizadas
permanecem distintas do QA manual.

## Limites

Não introduz corrente trifásica, cabos finais, proteção, queda de tensão ou
novas fontes normativas. O aceite acadêmico da G7 continua válido para o
desenvolvimento; a revisão profissional permanece pendente para eventual
uso profissional. Nenhuma alegação de conformidade integral é adicionada.
