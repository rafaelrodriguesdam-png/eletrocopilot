# Reconciliação do balanceamento com a main atual

Estado: contrato aprovado pelo usuário em 26/10/2026; implementação local
na branch isolada `fix/24g-balance-main-reconciliation`, aguardando revisão
do diff antes de commit/publicação.

## Problema

A PR #49 (`test/24g-balanceamento-e2e`) permanece aberta e com conflitos.
Na conferência de 26/10/2026, seu head era
`bf843d1fb2b92b049aa93a483e2fff26987972bf`; a main estava em
`16139c647baab57523c33324cde694a386f55a9a`.
A comparação encontrou 7 commits exclusivos da PR e 41 exclusivos da main.

O diff pendente acrescenta à sugestão de balanceamento as contribuições dos
circuitos que permanecem fixos nas fases, incluindo ligações 2F. Também inclui
comparação antes/depois e testes do ciclo de confirmação, cancelamento,
invalidação e regeneração. Esses trechos ainda não estão integrados à main.
Copiar a documentação antiga da PR substituiria informações posteriores,
inclusive sobre a beta, a G7 e os contratos JSON atuais.

## Entrega proposta

Reaproveitar a correção funcional da PR #49 sobre a main atual em uma branch
isolada: `fix/24g-balance-main-reconciliation`. Preservar as mudanças da G7,
JSON 1.4, pontos declarados, justificativa, reconciliação de cargas e as
decisões acadêmicas já aprovadas.

Atualizar somente a documentação necessária ao comportamento reconciliado.
A PR #49 fica como referência histórica até a entrega substituta ser revisada.

## Limites

Sem novas topologias, dados normativos, escolha de condutores/proteções,
PDF, IA, banco, login ou alteração do schema. A soma descritiva das magnitudes
por fase não será apresentada como corrente fasorial resultante.

## Evidências disponíveis

- Main/G7: CI #170 aprovada; 1.432 testes no head informado.
- Teste manual acompanhado em 26/10/2026 na beta principal: cozinha com
  3 pontos e 4 banheiros resulta em 1.300 VA na cozinha e 4.200 VA totais;
  removido o quarto banheiro, 1.800 VA e 4.000 VA, respectivamente.
- PR #49: CI #129 aprovada no head antigo. Essa execução não valida a futura
  reconciliação com a main atual.

## Autorização e próximo passo

O usuário aprovou este contrato em 26/10/2026 e autorizou a implementação
isolada. A implementação local e os testes estão concluídos. Commit,
publicação e integração serão avaliados a partir do diff e da validação
da entrega; esta implementação local não os executa.
