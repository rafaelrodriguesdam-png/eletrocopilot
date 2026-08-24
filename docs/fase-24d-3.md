# Fase 24D-3 — Integração reproduzível das métricas por fase

Esta subfase integra, em um único fluxo determinístico, os resultados
construídos nas Fases 24C, 24D-1 e 24D-2.

O fluxo parte de uma divisão de circuitos, de um plano manual explícito e
de um `CalculationFingerprint` já validável pelo mecanismo de proveniência.

## Encadeamento

A integração segue esta ordem:

1. calcula as correntes conforme o plano de ligações pelo fluxo reproduzível
   da Fase 24C;
2. agrega as correntes pelas fases explicitamente declaradas, conforme a 24D-1;
3. calcula as métricas descritivas de desequilíbrio, conforme a 24D-2;
4. devolve todos esses resultados associados ao mesmo
   `ResidentialReproducibleState`.

O resultado público é `ResidentialPhaseMetricsReproducibleResult`, contendo:

- `correntes`;
- `correntes_por_fase`;
- `metricas`;
- `estado_reproduzivel`.

## Reprodutibilidade

A 24D-3 reutiliza o estado reproduzível já produzido pela integração de
correntes da Fase 24C.

Nenhum novo fingerprint ou digest é criado para agregação ou métricas
derivadas.

A identidade reproduzível continua baseada nos dados técnicos de entrada e
no plano manual de ligações. Como agregação e métricas são funções
determinísticas desses resultados, podem ser reproduzidas a partir do mesmo
estado.

Os identificadores e timestamps internos dos `CalculationLedger` não são
usados como critério de igualdade entre duas execuções.

## Planos parciais

Planos parciais continuam permitidos.

Os mesmos `circuitos_pendentes` permanecem explicitamente preservados em:

- resultado de correntes;
- agregação por fase;
- métricas descritivas.

Nenhuma fase ou corrente é inferida para circuito sem associação.

## Alterações manuais

Se o usuário altera manualmente uma ligação de fase:

- o digest do plano muda;
- o estado reproduzível muda;
- a agregação por fase reflete a nova ligação;
- os extremos e diferenças descritivas são recalculados deterministicamente.

A 24D-3 não escolhe a nova fase. Ela apenas processa o plano manual fornecido.

## Escopo preservado

Esta fase não:

- altera o schema JSON;
- persiste resultados derivados;
- cria novo fingerprint ou digest;
- adiciona regra normativa;
- define limite de desequilíbrio;
- calcula percentual normativo;
- seleciona fase;
- sugere balanceamento;
- implementa Streamlit;
- seleciona condutores ou proteções;
- calcula queda de tensão.

Ligações trifásicas continuam bloqueadas conforme os limites atuais da
24C/24D-1.

## Evolução

Após a 24D-3 permanecem:

- **24D-4:** apresentação e interação para balanceamento manual — implementada;
- **24D-5:** regressões finais e encerramento da Fase 24D.

Sugestão automática determinística de fases permanece reservada para a
Fase 24E.
