# JSON Schema público do projeto 1.4

O contrato atual adiciona duas entradas opcionais por ambiente:

- `quantidade_pontos_tug_prevista`: total de pontos físicos TUG, incluindo os
  mínimos. Inteiro positivo até o limite operacional de 1.000.000; não é um
  limite normativo. `null` ou ausência mantém o modo mínimo estimado.
- `justificativa_analogia`: texto de até 500 caracteres. O motor exige texto
  não vazio para calcular ambientes análogos ao grupo cozinha/serviço.

O schema estrutural está em `schemas/eletrocopilot-project-1.4.schema.json`.
Ele não executa regras elétricas. O motor rejeita totais inferiores ao mínimo
aplicável e a coexistência de total explícito com cargas TUG legadas no mesmo
ambiente, que precisa ser reconciliada manualmente.

## Migração e preservação

`1.0 -> 1.1 -> 1.2 -> 1.3 -> 1.4`

O contrato de origem é validado antes de migrar. A etapa 1.3 para 1.4 adiciona
campos nulos sem inventar quantidades reais ou justificativas. Não converte
`Carga.quantidade` em pontos físicos e não exclui cargas históricas.

Ambientes análogos importados sem justificativa podem ser carregados, editados
e exportados, mas precisam da justificativa antes do cálculo. Unidades de carga
TUG importadas permanecem cargas declaradas, sem equivalência física inferida.
Adicionar um total explícito a esse ambiente exige reconciliação manual.

Os schemas 1.0 a 1.3 permanecem congelados e rejeitam os campos da versão 1.4.
Não existe downgrade automático nem persistência de resultados derivados.

## Efeito nas saídas

O motor distingue mínimo estimado, quantidade efetiva e origem. Essa quantidade
efetiva orienta o total abrangido, a potência de TUG e o circuito, sem duplicação.
Ledger, interface, memorial, relatório e CSV mostram a origem e a justificativa.
Quando o conjunto inclui estimativas, isso é identificado nas saídas.

Alterar qualquer campo invalida as identidades de entrada e os resultados
anteriores. Os planos de ligação e sugestões existentes ficam sujeitos aos
mecanismos de frescor. A política passa para `v0.13`; esse versionamento não
constitui aprovação normativa. A conferência física da bancada segue manual.
