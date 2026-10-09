# JSON Schema público do projeto 1.1 — histórico

O contrato histórico permanece congelado em:

`schemas/eletrocopilot-project-1.1.schema.json`

A versão `1.1` introduziu `project.sistema_alimentacao` como campo opcional.

Quando declarado, registra fases disponíveis, neutro, tensões e origem dos dados.
A ausência do campo significa que esses dados não foram declarados.

A versão corrente é `1.3`. Arquivos `1.1` continuam aceitos e seguem:

`1.1 -> 1.2 -> 1.3`

Essa migração altera somente `schema_version` e não inventa
`plano_ligacoes_circuitos`.

O plano de ligações não pertence ao contrato histórico `1.1`.
Não existe downgrade automático.
