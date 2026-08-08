# JSON Schema público do projeto 1.1

O contrato público corrente está em:

```text
schemas/eletrocopilot-project-1.1.schema.json
```

Identificador: `urn:eletrocopilot:schema:project:1.1`.

A versão `1.1` adiciona `project.sistema_alimentacao` como campo opcional. Quando
declarado, registra fases disponíveis, neutro, tensão fase-neutro, tensão
fase-fase e origem dos dados. Ausência significa que esses dados não foram
declarados.

O schema protege uma a três fases, unicidade, enums e coerências estruturais
básicas. A comparação entre `tensao_padrao_v` e as tensões declaradas continua
no runtime.

Compatibilidade suportada:

```text
1.0 ─────► 1.1
1.1 ─────► 1.1
```

Não existe downgrade automático. Há exemplos verificáveis em `schemas/examples`.
