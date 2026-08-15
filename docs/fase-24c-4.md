# Fase 24C-4 - integração da corrente ao estado reproduzível

## Objetivo

Integrar o resultado determinístico de corrente conforme o plano de ligações,
implementado na Fase 24C-3, ao estado reproduzível residencial existente.

A fase garante que o resultado de corrente calculado pertence ao mesmo estado
técnico identificado pelo `CalculationFingerprint` e pelo
`PlanoLigacoesCircuitos`, sem criar uma terceira identidade ou um digest
específico das correntes.

## Contrato público

Implementação principal:

`engineering/currents/connection_reproducible.py`

Novos contratos públicos:

- `ResidentialConnectionPlanCurrentReproducibleResult`;
- `calcular_correntes_plano_ligacoes_reproduziveis`.

O resultado imutável contém somente:

- `correntes: CircuitConnectionPlanCurrentResult`;
- `estado_reproduzivel: ResidentialReproducibleState`.

A API recebe:

- `CircuitDivisionResult`;
- `PlanoLigacoesCircuitos`;
- `CalculationFingerprint`.

O `SistemaAlimentacao` não é recebido separadamente. A função usa
exclusivamente `divisao.projeto.sistema_alimentacao`.

## Identidade reproduzível

A Fase 24C-4 preserva o contrato introduzido na Fase 24B-3.

O estado reproduzível continua sendo identificado por:

- digest do `CalculationFingerprint`;
- digest do plano de ligações;
- `state_digest` composto a partir dessas duas identidades.

Os resultados de corrente não recebem um digest adicional.

Isso ocorre porque, nas topologias atualmente suportadas, as correntes são
saídas determinísticas das entradas técnicas identificadas pelo fingerprint
combinadas com a escolha explícita representada pelo plano de ligações.

Não foram alteradas:

- `RESIDENTIAL_REPRODUCIBLE_STATE_SCHEMA_VERSION = "1.0"`;
- `RESIDENTIAL_CONNECTION_PLAN_DIGEST_SCHEMA_VERSION = "1.0"`.

## Ordem de validação

A orquestração segue uma ordem explícita:

1. validar os tipos de entrada;
2. obter o projeto da divisão;
3. exigir `SistemaAlimentacao` explícito no projeto;
4. reconstruir o fingerprint residencial usando o mesmo
   `project_schema_version` e os mesmos `explicit_parameters`;
5. exigir igualdade entre o digest reconstruído e o fingerprint fornecido;
6. somente então delegar o cálculo para
   `calcular_correntes_plano_ligacoes_circuitos`;
7. criar o `ResidentialReproducibleState`;
8. retornar correntes e estado reproduzível como um único resultado.

Assim, um fingerprint incompatível é rejeitado antes de qualquer cálculo de
corrente.

## Sistema de alimentação

Não existe parâmetro independente `sistema` na nova API.

O cálculo usa obrigatoriamente:

`divisao.projeto.sistema_alimentacao`

Isso impede combinar, por exemplo, um fingerprint criado para uma alimentação
com valores técnicos diferentes daqueles usados efetivamente no cálculo.

Projetos sem sistema de alimentação explícito são rejeitados. A tensão padrão
do projeto não é utilizada como fallback.

## Plano parcial

Planos parciais continuam válidos conforme o contrato existente.

A Fase 24C-4:

- calcula somente circuitos que possuem associação explícita;
- preserva `circuitos_pendentes`;
- não cria associações automaticamente;
- inclui o mesmo plano parcial no estado reproduzível;
- calcula o `connection_plan_digest` a partir desse plano real.

## Alteração somente de tensão

Uma alteração apenas das tensões nominais pode manter o plano estruturalmente
válido porque a identidade estrutural da alimentação não inclui os valores
nominais de tensão.

Nesse cenário:

- o `connection_plan_digest` permanece igual;
- o `CalculationFingerprint` muda;
- o `state_digest` muda;
- as correntes são recalculadas com o sistema atual.

## Alteração manual da ligação

Uma mudança manual de fase pode manter o mesmo fingerprint de cálculo, mas
altera:

- o digest do plano;
- o `state_digest`.

Isso preserva a separação entre identidade das entradas técnicas e identidade
da escolha manual de ligação.

## Plano obsoleto

Após a validação do fingerprint, a nova orquestração delega à Fase 24C-3 a
verificação de frescor estrutural do plano.

Planos incompatíveis com a divisão ou com a topologia atual continuam sendo
rejeitados antes do cálculo individual dos circuitos.

## Compatibilidade com a Fase 24C-3

A Fase 24C-4 não altera a matemática existente.

Continuam válidos:

- 1F+N suportado;
- 2F sem neutro suportado;
- fórmula `I = S / U`;
- resolução da tensão pela ligação explícita e pelo sistema de alimentação;
- plano parcial explícito;
- bloqueio de plano obsoleto;
- ordem determinística;
- Ledger produzido pelos cálculos reais.

A corrente trifásica continua explicitamente bloqueada. Nenhuma fórmula com
`sqrt(3)` foi introduzida.

## Compatibilidade com o motor histórico

O novo caminho não utiliza fallback para:

- `calcular_corrente_circuito`;
- `calcular_correntes_divisao_circuitos`.

O motor histórico permanece inalterado e independente.

## Validação focada

A nova suíte da Fase 24C-4 cobre:

- resultado composto coerente;
- determinismo do mesmo estado;
- mudança somente de tensão;
- mudança manual da ligação;
- rejeição de plano obsoleto;
- ausência de sistema de alimentação explícito;
- fingerprint pertencente a outro projeto técnico;
- fail-fast de fingerprint incompatível antes do cálculo;
- plano parcial reproduzível;
- rejeição de corrente 3F;
- ausência de fallback para o motor histórico.

O gate focado conjunto das Fases 24B-3, 24C-3 e 24C-4 resultou em
`40 passed`.

A suíte completa do projeto ainda deve ser executada antes do encerramento e
merge da fase.

## Fora do escopo

A Fase 24C-4 não implementa:

- alterações de Streamlit ou apresentação;
- alterações no JSON ou persistência;
- novo schema público;
- novo digest de correntes;
- escolha automática de fases;
- balanceamento;
- corrente trifásica;
- polos ou dimensionamento de proteção;
- queda de tensão;
- dimensionamento final de condutores;
- novas regras normativas.

## Próximo passo

A Fase 24C-5 deve integrar esse resultado à apresentação e concluir as
regressões finais da Fase 24C, sem alterar a matemática validada nas etapas
anteriores.