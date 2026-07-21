# ADR 0008 - Política de precisão, unidades e arredondamento

Status: Aceita

Data: 2026-07-21

## Contexto

O EletroCopilot calcula grandezas físicas com algoritmos determinísticos. O
domínio já possui Value Objects baseados em `Decimal`, enquanto a interface,
os adaptadores e os relatórios fazem conversões específicas para entrada ou
apresentação.

O comportamento observado antes desta decisão é:

- o contexto `Decimal` global não é alterado pelo projeto;
- o contexto padrão observado usa precisão 28 e `ROUND_HALF_EVEN`;
- divisões não terminantes, como potência aparente por tensão, já são limitadas
  por esse contexto antes de chegar à apresentação;
- o cálculo de pontos de iluminação usa blocos completos por divisão inteira;
- a quantidade de TUG por perímetro usa `ROUND_CEILING` de forma explícita;
- a apresentação usa `ROUND_HALF_UP`, normalmente com zero ou duas casas;
- o JSON canônico serializa decimais como texto em formato fixo, sem
  quantização visual;
- o CSV reutiliza os formatadores visuais;
- gráficos convertem resultados prontos de `Decimal` para `float`;
- widgets numéricos do Streamlit transitam por `float` antes da reconstrução
  com `Decimal(str(value))`;
- o Calculation Ledger registra entradas e resultado, mas ainda não modela
  separadamente texto original, resultado pré-apresentação, valor apresentado
  e metadados de arredondamento.

A política de segurança numérica da Fase 23C limita entradas externas para
evitar expansão, valores não finitos e operações inseguras. Esses limites são
de segurança computacional e não definem, por si só, a precisão matemática dos
cálculos.

## Unidades canônicas atuais

Cada Value Object representa uma grandeza e uma única unidade canônica:

| Value Object | Grandeza | Unidade canônica |
| --- | --- | --- |
| `AreaM2` | área | `m2` |
| `PerimetroM` | perímetro | `m` |
| `ComprimentoM` | comprimento | `m` |
| `PotenciaVA` | potência aparente | `VA` |
| `PotenciaW` | potência ativa | `W` |
| `TensaoV` | tensão | `V` |
| `CorrenteA` | corrente | `A` |
| `BitolaCondutorMM2` | seção de condutor | `mm2` |
| `QuedaTensaoPercentual` | queda de tensão percentual | `%` |

Temperatura ambiente e fatores de correção ainda são `Decimal` estruturados,
mas não possuem Value Objects próprios. Quantidades de pontos e unidades são
inteiros adimensionais.

## Decisão

### 1. Tipo numérico canônico

`Decimal` é o tipo canônico das grandezas físicas no domínio. `float` não deve
ser introduzido no motor de engenharia nem armazenado dentro dos Value Objects.

Entradas textuais devem ser convertidas diretamente com `Decimal(texto)` ou
por um validador equivalente. Não se deve usar `Decimal(float_value)` nem fazer
uma passagem desnecessária por `float` antes da conversão.

Adaptadores que já recebem `float` de uma biblioteca devem reconstruir o valor
com `Decimal(str(value))`, validar a fronteira e manter essa limitação fora do
domínio.

### 2. Unidades e compatibilidade dimensional

Cada Value Object possui uma unidade canônica única. Conversões implícitas de
unidade não são permitidas.

Operações entre grandezas incompatíveis não são permitidas. As fórmulas devem
receber Value Objects dos tipos esperados, extrair seus valores somente dentro
do cálculo determinístico e devolver outro Value Object com a unidade correta.

O projeto não possui álgebra dimensional automática. Portanto, type hints,
validações de instância, testes e revisão humana continuam necessários para
impedir combinações indevidas de valores `.valor`.

### 3. Precisão de cálculo

Cálculos intermediários preservam a precisão disponível e não recebem
arredondamento meramente visual. Não se aplica `quantize()` ao motor apenas
para produzir uma saída mais curta.

Esta ADR não define uma nova precisão global. O comportamento vigente continua
dependendo do contexto `Decimal` padrão observado, com precisão 28 e
`ROUND_HALF_EVEN`, até que uma fase própria avalie e versione um contexto
explícito por algoritmo ou por política técnica.

Neste documento, "resultado exato" significa o resultado computacional antes
do arredondamento de apresentação. Em divisões não terminantes, ele pode já
refletir o arredondamento inevitável do contexto `Decimal`; não significa uma
expansão matemática infinita armazenada sem perda.

### 4. Arredondamento

Arredondamento ocorre na apresentação, salvo quando a própria operação
determinística exige uma decisão discreta ou quando uma política técnica ou
normativa explicitamente versionada determinar outra regra.

Os arredondamentos observados permanecem classificados assim:

- divisão inteira de blocos de área: decisão discreta do algoritmo de
  iluminação;
- `ROUND_CEILING` para pontos de TUG por perímetro: decisão discreta explícita
  do algoritmo vigente;
- `ROUND_HALF_UP` em formatadores: apresentação, sem alteração do Value Object;
- `normalize()` da assinatura: canonicalização de entrada, não arredondamento;
- formato fixo do JSON: serialização, não arredondamento.

Nenhuma nova regra de arredondamento é atribuída à ABNT NBR 5410 nesta ADR.
Regras normativas futuras permanecem bloqueadas até existir fonte oficial ou
licenciada, referência interna, versão de política e testes próprios.

### 5. Calculation Ledger

O contrato futuro do Ledger deve diferenciar, quando houver arredondamento:

1. entrada original recebida na fronteira;
2. valor canônico efetivamente usado no cálculo;
3. resultado computacional antes da apresentação;
4. valor apresentado após arredondamento;
5. modo de arredondamento;
6. momento e finalidade do arredondamento.

O modelo atual registra `entradas`, `formula`, `resultado` e justificativas,
mas não possui todos esses campos de forma estruturada. Esta ADR não altera o
modelo. Uma evolução futura do Ledger deve ter fase própria, compatibilidade
avaliada e testes de rastreabilidade.

### 6. Conversão para float

Conversão para `float` só é permitida em adaptadores que realmente a exijam,
como a preparação de dados para gráficos ou widgets Streamlit. Ela deve ocorrer
depois do cálculo e, em evolução futura, deve confirmar explicitamente
finitude e faixa segura no próprio adaptador.

`float` não deve voltar do adaptador para o motor como resultado calculado.

### 7. Biblioteca de unidades

Pint não será adicionado nesta fase. Os Value Objects atuais cobrem as
grandezas necessárias ao MVP e mantêm o domínio independente de uma nova
dependência. A decisão pode ser reavaliada se conversões de unidade, novas
dimensões ou composição dimensional tornarem a solução atual insuficiente.

## Consequências positivas

- Torna explícita a separação entre precisão de cálculo e arredondamento visual.
- Mantém unidades e `Decimal` no domínio sem adicionar dependências.
- Evita apresentar limitações computacionais como regras elétricas.
- Define a direção futura para rastreabilidade de arredondamento no Ledger.
- Cria um portão para futuras regras normativas de precisão.

## Consequências negativas e limites

- O contexto Decimal ainda é implícito e pode afetar divisões não terminantes.
- Os Value Objects não impedem dimensionalmente toda operação incorreta após a
  extração manual de `.valor`.
- O Ledger atual não implementa a separação completa decidida nesta ADR.
- Os gráficos atuais convertem para `float` sem uma validação local explícita.
- O Streamlit usa widgets numéricos baseados em `float`, podendo limitar a
  fidelidade lexical da entrada antes de `Decimal(str(value))`.
- Potência e tensão são mostradas como inteiros, e corrente, área e comprimento
  com duas casas; essa escala visual não é uma política normativa.

## Decisões pendentes

- Avaliar se cada algoritmo precisa de contexto Decimal explícito e versionado.
- Definir uma estrutura compatível para os novos campos de arredondamento do
  Ledger.
- Definir validação local de finitude e faixa antes de `Decimal -> float` nos
  gráficos.
- Avaliar widgets textuais quando a preservação decimal exata da entrada for
  requisito de produto.
- Versionar escalas de apresentação por grandeza sem confundi-las com limites
  técnicos.
- Avaliar Value Objects para temperatura e fatores adimensionais.
- Reavaliar Pint apenas diante de necessidade dimensional concreta.

## Observações

Esta decisão documenta o contrato matemático e a direção arquitetural. Ela não
modifica cálculo, resultado, JSON, CSV, gráfico, relatório, interface, teste ou
regra normativa existente.
