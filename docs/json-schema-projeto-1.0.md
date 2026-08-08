# JSON Schema público do projeto 1.0 — histórico

O contrato histórico permanece congelado em:

```text
schemas/eletrocopilot-project-1.0.schema.json
```

Identificador: `urn:eletrocopilot:schema:project:1.0`.

A versão corrente é `1.1`, mas arquivos `1.0` continuam aceitos como origem. Um
documento declarado `1.0` é validado como `1.0` antes da migração. O campo
`sistema_alimentacao` não pertence a esse contrato.

A migração `1.0 → 1.1` apenas atualiza `schema_version`; não inventa fases,
neutro ou tensões. Novas exportações usam `1.1`.
