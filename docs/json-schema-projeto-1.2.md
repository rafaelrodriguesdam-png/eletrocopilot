# JSON Schema histórico do projeto 1.2

O contrato histórico permanece congelado em:

`schemas/eletrocopilot-project-1.2.schema.json`

A versão `1.2` preserva o projeto da versão `1.1` e adiciona o campo opcional
de raiz `plano_ligacoes_circuitos`.

A compatibilidade suportada é:

`1.0 -> 1.1 -> 1.2 -> 1.3 -> 1.4`

A versão corrente é `1.4`. O contrato 1.2 permanece congelado; consulte
`docs/json-schema-projeto-1.3.md` para as classificações adicionadas.

As migrações não inventam sistema de alimentação nem plano de ligações.

## Plano persistido

Quando presente, o plano registra somente informações estruturais:

- `assinatura_divisao`;
- `assinatura_alimentacao`;
- `associacoes`;
- `identificacao_circuito`;
- `fases_utilizadas`;
- `neutro_utilizado`.

As assinaturas usam SHA-256 canônico em hexadecimal lowercase.

Quando não existe plano, o campo é omitido. `null` explícito é rejeitado.

O runtime complementa o JSON Schema com invariantes de domínio,
compatibilidade com a divisão e a alimentação e classificação de frescor.

## Fora do escopo

O JSON `1.2` não implementa nem persiste corrente calculada pela ligação,
balanceamento automático, seleção automática de fases, polos de proteção,
queda de tensão ou dimensionamento final de condutores.

A migração final para 1.4 adiciona campos nulos de pontos previstos e justificativa.
Consulte [o contrato corrente](json-schema-projeto-1.4.md).
