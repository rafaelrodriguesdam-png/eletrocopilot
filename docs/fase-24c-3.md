# Fase 24C-3 - integracao da corrente com o plano de ligacoes

## Objetivo

Integrar o cálculo individual da Fase 24C-2 ao `PlanoLigacoesCircuitos`, sem
alterar a matemática do cálculo ou substituir o motor histórico.

Objetivos específicos:

- integrar o caminho de cálculo por `LigacaoCircuito` ao plano explícito;
- não modificar as fórmulas ou comportamentos da 24C-2;
- não introduzir fallback para o motor histórico de corrente.

## Contrato público

Implementação técnica principal: `engineering/currents/connection_plan.py`.

As APIs públicas relevantes:

- `CircuitConnectionPlanCurrentResult` — resultado agregado do cálculo segundo o plano;
- `calcular_correntes_plano_ligacoes_circuitos(divisao, *, plano, sistema)` — orquestração principal;
- resultado inclui:
  - circuitos calculados (em ordem determinística conforme `divisao.circuitos`);
  - `circuitos_pendentes` (identificadores dos circuitos sem associação);
  - `CalculationLedger` consolidado contendo apenas os passos realmente calculados.

## Fluxo de execução

1. validar tipos de entrada (divisão, plano, sistema);
2. verificar frescor do plano usando `plano_ligacoes_esta_atualizado`;
3. reprovar/bloquear plano obsoleto antes de qualquer cálculo;
4. percorrer `divisao.circuitos` em ordem determinística;
5. calcular somente os circuitos que possuem associação explícita no plano;
6. usar exclusivamente `calcular_corrente_circuito_por_ligacao` (Fase 24C-2) para cada ligação;
7. registrar circuitos sem associação como pendentes, sem criar passos de cálculo artificiais;
8. consolidar o ledger agregando apenas os passos produzidos pelos cálculos individuais.

## Plano parcial

- planos parciais são válidos e aceitos pela orquestração;
- planos parciais não são completados automaticamente pelo motor;
- circuitos sem associação ficam explicitamente listados em `circuitos_pendentes`;
- não existe fallback automático para `calcular_corrente_circuito` nem para `calcular_correntes_divisao_circuitos` do motor histórico.

## Plano obsoleto

- um plano obsoleto é rejeitado imediatamente (fail-fast) antes de tentar quaisquer cálculos;
- alterações na divisão de circuitos ou na topologia do `SistemaAlimentacao` podem tornar um plano obsoleto conforme o contrato existente das Fases 24B;
- não duplicar lógica de freshness: usar diretamente `plano_ligacoes_esta_atualizado`, sem depender de `engineering.provenance.residential_connections` nesta fase.

## Mudança apenas de tensão

- se a topologia estrutural do plano permanecer válida, o plano continua utilizável;
- a corrente é recalculada com os valores atuais do `SistemaAlimentacao` (por exemplo, nominal fase-fase atualizado);
- o plano representa a ligação estrutural (topologia), não congela valores de tensão/corrente.

## Compatibilidade com 24C-2

- `1F+N` continua suportado;
- `2F` sem neutro continua suportado;
- `3F` continua explicitamente sem cálculo (rejeitado);
- não introduzir `sqrt(3)` nem cálculo trifásico;
- conflito entre tensão declarada e tensão resolvida pela ligação continua sendo erro reportado pelo calculador individual;
- todas as validações técnicas permanecem centralizadas no calculador individual da 24C-2.

## Determinismo

- os resultados calculados seguem a ordem de `divisao.circuitos`, independentemente da
  ordem das associações fornecidas ao plano;
- `circuitos_pendentes` preservam a mesma ordem estrutural;
- não há escolha automática de fase, balanceamento ou realocação de ligações pelo motor.

## Rastreabilidade e ledger

- o ledger agregado reutiliza os passos dos resultados individuais sem inventar passos intermediários para circuitos pendentes;
- não criar passo artificial para um circuito que não foi calculado por falta de associação;
- os passos inscritos mantêm referência à regra técnica aplicada (`ECOP-CIRCUIT-APPARENT-CURRENT` quando aplicável).

## Separação arquitetural

- a 24C-3 usa diretamente a função `plano_ligacoes_esta_atualizado` para decidir frescor;
- não depende de `engineering.provenance.residential_connections` para a orquestração interna;
- integração dos resultados de corrente conforme o plano ao estado/fluxo reproduzível pertence à Fase 24C-4; a persistência do plano já existe desde a Fase 24B-5.

## Validação (testes existentes)

Testes automatizados cobrem os casos principais da 24C-3:

- plano completo calcula todos os circuitos associados;
- plano parcial retorna pendentes explicitamente;
- ordem determinística dos resultados calculados;
- ordem determinística dos pendentes;
- plano obsoleto por divisão rejeitado (stale by division);
- plano obsoleto por topologia rejeitado (stale by topology);
- fail-fast antes de invocar o cálculo individual quando o plano está stale;
- mudança somente de tensão recalcula correntes com novos valores;
- 3F é rejeitado;
- incompatibilidade de tensão declarada é propagada como erro;
- tipos inválidos são rejeitados;
- ledger agregado contém apenas passos reais;
- ausência de fallback para o motor histórico.

## Fora do escopo

- integração ao fluxo/estado reproduzível da Fase 24C-4;
- apresentação/Streamlit (Fase 24C-5);
- alterações no JSON ou na persistência já existente do plano;
- escolha automática de fases ou balanceamento (24D / 24E);
- cálculo trifásico (sqrt(3)) e corrente trifásica;
- seleção final de disjuntores, DR, DPS, queda de tensão ou condutores finais;
- novas regras normativas não discutidas explicitamente nesta fase.

## Próximo passo

- Fase 24C-4: integração dos resultados conforme o plano ao fluxo/estado reproduzível, preservando fingerprint, digest e freshness.
