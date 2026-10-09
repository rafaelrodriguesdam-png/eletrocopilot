# Fase 23J — Auditoria normativa e segregação dos circuitos TUG

## Objetivo

Corrigir a política preliminar de divisão de circuitos que agrupava todas as
tomadas de uso geral da residência em um único `CIR-TUG-01`.

A fase transforma um achado técnico observado na interface em uma correção
rastreável no motor, na política residencial, no `RulesetManifest`, nos casos
de referência, nos relatórios e nos testes automatizados.

## Problema identificado

O comportamento anterior reunia no mesmo circuito TUG ambientes gerais e
ambientes do grupo funcional de cozinha e serviço. Assim, uma residência com
sala, cozinha e lavanderia poderia apresentar apenas:

```text
CIR-TUG-01
```

Esse resultado era um agrupamento lógico inicial da Fase 4, mas sua apresentação
podia ser interpretada como uma divisão técnica suficientemente resolvida.

## Decisão adotada

A política residencial passa a separar os circuitos preliminares de TUG em dois
grupos:

```text
CIR-TUG-GER-01
Ambientes gerais, isto é, ambientes que não pertencem ao grupo cozinha/serviço.

CIR-TUG-CS-01
Cozinha, copa, copa-cozinha, cozinha-área de serviço, área de serviço,
lavanderia e locais análogos classificados manualmente para esse grupo.
```

A classificação é funcional e explícita. A fase não introduz a categoria
genérica “ambiente molhado” e não afirma que toda combinação entre ambientes
secos e molhados seja tratada por uma única regra universal.

A iluminação continua agrupada em `CIR-ILU-01`, e a política conservadora de um
circuito por carga específica continua vigente.

## Referência normativa e limite de uso

A fonte normativa de referência do MVP permanece a ABNT NBR 5410:2004, versão
corrigida 2008.

O repositório não reproduz o texto integral nem tabelas protegidas da norma. A
implementação registra uma interpretação interna rastreável para a segregação
do grupo cozinha/serviço e continua sujeita a revisão profissional.

Esta fase não representa certificação, aprovação de projeto ou declaração de
conformidade integral.

## Alterações no motor

A construção de um único circuito TUG foi substituída pela construção de uma
coleção de circuitos por grupo funcional.

A classificação reutiliza os tipos já presentes em
`TUG_QUANTITY_POLICY.cooking_service_types`, evitando uma segunda taxonomia
divergente.

A potência total prevista do projeto é preservada. O que muda é a distribuição
da parcela TUG entre circuitos diferentes. Como consequência, as correntes por
circuito também passam a refletir as parcelas separadas.

## Política e governança

O campo:

```text
group_tug_in_single_circuit
```

foi substituído por:

```text
separate_cooking_service_tug
```

A versão da política efetiva passou de:

```text
EletroCopilot NBR5410 residencial MVP v0.9
```

para:

```text
EletroCopilot NBR5410 residencial MVP v0.10
```

O `RulesetManifest` continua com estado `DRAFT`.

Hash de conteúdo do ruleset da Fase 23J:

```text
3c800471096cc4c803eb96ca520e1f615a081ceb487df18cbf7fc5fe13448a54
```

O hash identifica o conteúdo efetivo versionado. Ele não comprova correção
técnica, certificação ou conformidade normativa.

## Teste de regressão

Foi criado um teste que reproduz o cenário com:

- sala;
- cozinha;
- lavanderia.

O teste exige:

1. pelo menos dois circuitos de TUG;
2. preservação da soma das potências TUG;
3. ausência de qualquer circuito que misture o grupo cozinha/serviço com os
   demais ambientes.

Antes da correção, o teste falhava porque o motor retornava somente um
`CIR-TUG-01`. Depois da correção, ele passa com `CIR-TUG-GER-01` e
`CIR-TUG-CS-01`.

## Impactos deliberadamente atualizados

A mudança alterou de forma intencional:

- quantidade e identificação dos circuitos em cenários mistos;
- correntes calculadas por circuito TUG;
- bloqueios preliminares de condutores por circuito;
- lista inicial de materiais;
- memorial Markdown;
- relatório consolidado;
- snapshots;
- CSV de circuitos;
- metadados do caso de referência composto;
- fingerprints dos oito casos de referência;
- payload e hash do `RulesetManifest`.

Os fingerprints foram recalculados diretamente pelo motor e verificados quanto
ao determinismo.

## Evidências de validação

Foram executados com sucesso:

```text
Black --check
Ruff
MyPy
Pytest completo
MkDocs build --strict
git diff --check
```

A suíte completa chegou a 100% sem `FAILED` ou `ERROR`.

O aviso atual do Material for MkDocs sobre mudanças futuras no MkDocs 2.0 não é
uma falha desta fase e não motivou alteração de dependências.

## Limitações preservadas

Os circuitos continuam preliminares. Esta fase não implementa:

- seleção final de condutores;
- disjuntores;
- proteção DR;
- DPS;
- queda de tensão;
- dimensionamento de eletrodutos;
- sistema de alimentação e fases;
- balanceamento;
- diagrama unifilar;
- declaração de conformidade completa;
- banco de dados, login ou armazenamento em nuvem;
- inteligência artificial decisória.

O banheiro não recebeu nesta fase um circuito TUG próprio. Requisitos de DR,
volumes e demais condições específicas devem entrar em etapas normativas
separadas e rastreáveis.

## Demonstração acadêmica

A demonstração recomendada ao professor compara o comportamento anterior e o
novo:

```text
Antes:
CIR-TUG-01 — sala, cozinha e lavanderia.

Depois:
CIR-TUG-GER-01 — sala.
CIR-TUG-CS-01  — cozinha e lavanderia.
```

Em seguida, deve-se mostrar:

- preservação da potência total;
- correntes separadas;
- justificativas técnicas dos circuitos;
- estado preliminar dos condutores;
- versão `v0.10` e hash do ruleset;
- teste automatizado que impede a regressão.

## Próxima fase

A tela de revisão e apresentação do projeto foi reposicionada para a Fase 23K.

Antes de avançar para alimentação, fases, quadro de cargas e diagrama, a próxima
evolução normativa deve estruturar achados verificáveis, incluindo estados como
atendido, não atendido, pendente, bloqueado e não aplicável.
