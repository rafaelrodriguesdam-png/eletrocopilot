# JSON Schema do projeto 1.7

A versão 1.7 acrescenta a coleção opcional `quedas_montante` ao contrato 1.6.
O schema público está em `schemas/eletrocopilot-project-1.7.schema.json`.
A fronteira Pydantic valida também restrições semânticas de Decimal, data,
ligação e unicidade por circuito. O limite é de 503 registros, igual ao de
comprimentos de circuitos. O limite global de arquivo continua 1 MiB.

Cada declaração registra `contexto` (identificação, assinatura e versão,
ligação explícita e tensão de referência), `queda_v`, `origem_percurso`,
`destino_percurso`, `tipo_informacao`, `fonte`, `revisao_fonte`,
`data_referencia` (AAAA-MM-DD) e `justificativa_uso`.

A ausência da coleção ou a coleção vazia não significa queda zero. O valor
zero explícito exige os mesmos campos de proveniência. Valores maiores ou
iguais à tensão de referência são preservados; a consulta exige revisão.
Não são persistidos estados derivados, confirmação de editor ou resultados.
A assinatura importada não autentica a entrada; a consulta do núcleo compara
o contexto atual e mantém registros órfãos para revisão ou remoção explícita.

As versões 1.0 a 1.6 são validadas conforme os seus contratos antes de migrar.
A migração 1.6 → 1.7 só altera a versão; a coleção ausente é reconstruída vazia.
O exportador usa texto decimal fixo, e o importador aceita tokens numéricos
sem passar por float. A assinatura de atualidade usa todos os campos da coleção
ordenados por identidade de circuito, sem incluir resultados derivados.

A implementação da PR #94 foi validada no commit `2a34640` pela CI nº 257,
por QA independente em navegador e por testes em aparelho físico Android.
O aceite humano e a integração são etapas separadas. Veja o
[registro de QA e suas ressalvas](qa-queda-montante.md).
Não calcula queda acumulada, não muda os cálculos existentes e não altera
a seleção de cabos ou proteções.
Veja o [contrato de entrada a montante](contrato-entrada-queda-montante.md).
