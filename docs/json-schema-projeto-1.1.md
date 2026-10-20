# JSON Schema público do projeto 1.1 — histórico

O contrato histórico permanece congelado em:

`schemas/eletrocopilot-project-1.1.schema.json`

A versão `1.1` introduziu `project.sistema_alimentacao` como campo opcional.

Quando declarado, registra fases disponíveis, neutro, tensões e origem dos dados.
A ausência do campo significa que esses dados não foram declarados.

A versão corrente é `1.4`. Arquivos `1.1` continuam aceitos e seguem:

`1.1 -> 1.2 -> 1.3 -> 1.4`

As etapas até 1.3 alteram somente `schema_version` e não inventam
`plano_ligacoes_circuitos`. A etapa 1.4 acrescenta as novas entradas como nulas.

O plano de ligações não pertence ao contrato histórico `1.1`.
Não existe downgrade automático.

A migração final para 1.4 adiciona campos nulos de pontos previstos e justificativa.
Consulte [o contrato corrente](json-schema-projeto-1.4.md).
