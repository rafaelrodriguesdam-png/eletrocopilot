# Fase 24B-3 — Estado reproduzível e frescor das ligações

## Objetivo

Integrar o plano explícito de ligações da Fase 24B-2 ao estado técnico
reproduzível do produto sem alterar o escopo do `CalculationFingerprint` e sem
antecipar a interface da Fase 24B-4.

A fase introduz no core:

- identidade determinística completa da escolha de ligações;
- estado reproduzível composto entre cálculo e plano;
- frescor estrutural do plano;
- comparação independente entre cálculo, plano e estado composto.

Nenhuma regra desta fase calcula corrente conforme a ligação, escolhe fases
automaticamente ou realiza balanceamento.

## Fronteira com os fingerprints existentes

O `CalculationFingerprint` residencial continua sendo a identidade das entradas
técnicas de cálculo, ruleset e engine.

A Fase 24B-3 não adiciona o plano de ligações ao payload desse fingerprint.
Isso evita declarar que uma escolha manual de fase já participa de cálculos que
ainda não usam a ligação.

O estado reproduzível composto referencia:

- `calculation_fingerprint.fingerprint_digest`;
- digest completo do plano de ligações, quando houver.

Assim, a identidade do cálculo e a identidade da escolha manual permanecem
separadas, mas podem ser comparadas como um único estado técnico.

## Digest do plano

`create_residential_connection_plan_digest()` calcula um SHA-256 canônico sobre:

- versão do schema do digest;
- assinatura da divisão;
- assinatura da topologia de alimentação;
- identificação de cada circuito associado;
- fases utilizadas;
- uso ou não do neutro.

Esse digest representa a escolha explícita completa. Ele não substitui as
assinaturas menores da Fase 24B-2.

## Estado reproduzível composto

`ResidentialReproducibleState` é imutável e contém:

- versão do schema;
- `CalculationFingerprint`;
- `PlanoLigacoesCircuitos` opcional;
- digest do plano opcional;
- `state_digest`.

O `state_digest` é calculado deterministicamente a partir da versão do schema,
do digest do fingerprint de cálculo e do digest do plano.

A ausência de plano é representada explicitamente por `None`; ela não é
confundida com erro.

## Frescor estrutural do plano

`ResidentialConnectionPlanFreshness` possui três estados:

- `NAO_DEFINIDO`;
- `ATUALIZADO`;
- `DESATUALIZADO`.

`determine_residential_connection_plan_freshness()` compara o plano atual com a
divisão atual e a topologia de alimentação atual usando o mecanismo da Fase
24B-2.

Uma alteração apenas de tensão nominal pode manter o plano `ATUALIZADO`.
Uma alteração da topologia ou da identidade estrutural da divisão pode torná-lo
`DESATUALIZADO`.

## Frescor reproduzível composto

`ResidentialReproducibleFreshness` mantém dimensões independentes:

- `connection_plan_freshness`;
- `calculation_fingerprint_matches`;
- `connection_plan_digest_matches`;
- `state_digest_matches`.

Essa separação evita reduzir situações diferentes a um único booleano.

Exemplos:

- mudar somente 220 V para 230 V pode manter a escolha de ligação válida, mas
  alterar o fingerprint de cálculo e o estado composto;
- trocar manualmente F1 por F2 pode manter o cálculo igual e o plano
  estruturalmente válido, mas alterar o digest da escolha e o estado composto;
- mudar a topologia pode tornar o plano estruturalmente desatualizado;
- não possuir plano antes nem agora pode produzir um estado composto idêntico,
  ainda que o frescor do plano seja `NAO_DEFINIDO`.

Como o `state_digest` é composto pelos dois digests, o contrato exige a
invariante:

`state_digest_matches == calculation_fingerprint_matches and connection_plan_digest_matches`

O frescor estrutural do plano permanece independente dessa invariante.

## Validação

Os contratos rejeitam:

- fingerprint de tipo inválido;
- plano de tipo inválido;
- divisão de tipo inválido;
- sistema de alimentação de tipo inválido;
- digests fora do formato SHA-256 esperado;
- combinações booleanas impossíveis no frescor composto;
- alteração de instâncias imutáveis.

## Fora do escopo

A Fase 24B-3 não implementa:

- editor Streamlit de ligações;
- armazenamento do plano na sessão da interface;
- persistência JSON;
- alteração do schema público;
- cálculo de tensão pela ligação;
- cálculo de corrente pela ligação;
- polos de proteção;
- dimensionamento de proteção;
- balanceamento manual ou automático;
- novas regras normativas.

A apresentação passa a criar e consumir esse estado somente na Fase 24B-4,
quando existir um plano de ligações real na interface.

## Arquivos principais

- `src/eletrocopilot/engineering/provenance/residential_connections.py`;
- `tests/unit/engineering/test_residential_connection_provenance.py`.

## Testes

A cobertura focada possui 17 testes e verifica:

- determinismo do digest do plano;
- alteração manual da ligação;
- alteração apenas de tensão;
- alteração de topologia;
- ausência explícita de plano;
- imutabilidade;
- validação de tipos;
- igualdade integral do estado atual;
- frescor independente de cálculo e plano;
- remoção do plano;
- coerência obrigatória de `state_digest_matches`.

## Próxima etapa

A Fase 24B-4 deve introduzir a interface manual de ligação por circuito e
consumir os contratos de estado e frescor definidos nesta fase.

A corrente conforme o tipo de ligação continua reservada para a Fase 24C.
