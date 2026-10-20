# JSON Schema público do projeto 1.0 — histórico

O contrato histórico permanece congelado em:

`schemas/eletrocopilot-project-1.0.schema.json`

A versão corrente é `1.4`, mas arquivos `1.0` continuam aceitos como origem.

Um documento declarado `1.0` é validado como `1.0` antes de qualquer migração.
O campo `sistema_alimentacao` e o plano de ligações não pertencem a esse contrato.

A evolução suportada é:

`1.0 -> 1.1 -> 1.2 -> 1.3 -> 1.4`

A migração `1.0 -> 1.1` não inventa sistema de alimentação.
A migração `1.1 -> 1.2` não inventa plano de ligações.

Novas exportações usam `1.4`.

A migração final para 1.4 adiciona campos nulos de pontos previstos e justificativa.
Consulte [o contrato corrente](json-schema-projeto-1.4.md).
