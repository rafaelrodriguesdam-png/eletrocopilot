# Fase 23D - ADR de precisão, unidades e arredondamento

## Objetivo

Documentar o contrato matemático vigente do EletroCopilot sem alterar o
comportamento do produto. A fase cria o ADR 0008 e registra o que hoje é
precisão de cálculo, decisão discreta, arredondamento visual, serialização ou
conversão exigida por adaptador.

## Arquivos examinados

O levantamento abrangeu:

- `domain/value_objects/physical_quantities.py` e validações numéricas;
- DTOs e o caso de uso de criação de projeto;
- entidades `Carga`, `Ambiente`, `Projeto` e critérios de instalação;
- segurança numérica da Fase 23C;
- iluminação, TUG, TUE, previsão, circuitos, corrente e condutores;
- modelos e usos do Calculation Ledger;
- políticas parametrizadas em `standards/nbr5410`;
- flow e widgets Streamlit;
- JSON local, CSV, gráficos e formatadores dos relatórios;
- ADRs, governança e OpenSpec existentes.

## Mapa do fluxo numérico

```text
Entrada Streamlit (number_input: int/float)
  -> Decimal(str(value)) no adaptador
  -> validação de segurança no flow
  -> DTO Pydantic com Decimal
  -> caso de uso
  -> Value Objects com Decimal e unidade canônica
  -> motor determinístico
  -> Value Objects de resultado + Calculation Ledger
  -> Markdown/CSV com formatação visual
  -> gráficos com conversão final para float

Entrada JSON (texto ou número JSON)
  -> json.loads
  -> Pydantic e política de segurança numérica
  -> Decimal
  -> StreamlitProjectInput
  -> mesmo fluxo determinístico
```

O JSON canônico exporta os valores decimais como strings em formato fixo. Isso
evita uma passagem por `float` no round-trip produzido pelo próprio sistema.

## Value Objects numéricos

| Objeto | Unidade | Uso atual |
| --- | --- | --- |
| `AreaM2` | `m2` | ambientes e previsão de iluminação/TUG |
| `PerimetroM` | `m` | quantidade mínima de TUG |
| `ComprimentoM` | `m` | critério preparado para condutores |
| `PotenciaVA` | `VA` | cargas, previsão e circuitos |
| `PotenciaW` | `W` | modelado, sem cálculo ativo encontrado |
| `TensaoV` | `V` | projeto, carga, circuito e corrente |
| `CorrenteA` | `A` | corrente aparente e capacidade parametrizada |
| `BitolaCondutorMM2` | `mm2` | dados parametrizados e seleção preliminar bloqueável |
| `QuedaTensaoPercentual` | `%` | modelado, sem cálculo ativo implementado |

Temperatura ambiente e fatores de correção usam `Decimal` diretamente. Essa
diferença foi registrada como decisão pendente, não corrigida nesta fase.

## Operações encontradas

- Iluminação: subtração de áreas, divisão inteira por bloco, multiplicação de
  potência por quantidade de blocos e soma com a potência base.
- TUG: divisão perímetro/passo com `ROUND_CEILING`, multiplicações por número
  de pontos e soma das faixas de potência.
- TUE: potência unitária multiplicada pela quantidade e somada por ambiente.
- Previsão: somas de `PotenciaVA` por ambiente e projeto.
- Circuitos: somas de potências associadas.
- Corrente: `CorrenteA = PotenciaVA / TensaoV`.
- Condutores: ordenação por seção e comparação entre capacidade e corrente;
  não foi encontrada nova aritmética de correção ativa no fluxo padrão.

As fórmulas operam sobre `.valor` dentro de módulos determinísticos e
reconstroem o Value Object do resultado. Não existe álgebra dimensional
automática.

## Contexto Decimal observado

O projeto não chama `getcontext()` para alterar o contexto e não usa
`localcontext()` nos cálculos. No ambiente inspecionado, o contexto vigente é:

- precisão: 28;
- arredondamento: `ROUND_HALF_EVEN`;
- `Emin`: `-999999`;
- `Emax`: `999999`;
- `clamp`: `0`.

A Fase 23C limita entradas externas a 28 dígitos significativos e a faixas
operacionais menores. Esses limites protegem o processamento, mas não criam um
novo contexto aritmético global.

## Arredondamentos e transformações encontrados

| Local | Comportamento | Classificação |
| --- | --- | --- |
| Iluminação | `excesso // bloco` | decisão discreta do algoritmo |
| Quantidade de TUG | `ROUND_CEILING` | decisão discreta explícita |
| Corrente | divisão no contexto Decimal vigente | precisão intermediária implícita |
| `format_decimal_br` | `ROUND_HALF_UP` | apresentação |
| `format_integer_br` | `ROUND_HALF_UP` para inteiro | apresentação |
| Potência e tensão | zero casas | apresentação |
| Corrente, área e comprimento | duas casas | apresentação |
| Assinatura | `normalize()` | canonicalização, sem arredondamento |
| JSON | formato fixo | serialização, sem quantização visual |

O CSV reutiliza os formatadores visuais. O Ledger mantém valores `Decimal` nas
entradas e no resultado, mas os renderizadores podem apresentar esses valores
com as regras acima.

## Conversões para float

Foram encontradas duas fronteiras principais:

1. Streamlit: valores importados ou existentes são convertidos para `float`
   para preencher `number_input`; a coleta volta por `Decimal(str(value))`.
2. Gráficos: potências e correntes calculadas são convertidas para `float`
   porque a camada visual exige escala numérica simples.

Não foi encontrada conversão para `float` dentro do motor de engenharia. A
Fase 23C possui testes de finitude no maior envelope aceito, mas `charts.py`
ainda não faz uma verificação local explícita antes de cada conversão.

## Calculation Ledger

O modelo atual oferece:

- `LedgerValue` com valor `Decimal` ou texto e unidade opcional;
- `Formula` com expressão e variáveis;
- `CalculationStep` com entradas, regras, justificativa e resultado;
- `CalculationLedger` como coleção imutável de passos.

Ele não diferencia estruturalmente o texto original recebido, o valor
canônico usado, o resultado antes da apresentação, o valor apresentado e o
modo de arredondamento. O ADR estabelece esse contrato para evolução futura,
sem modificar o modelo nesta fase.

## Riscos e inconsistências

- O contexto Decimal de cálculo é implícito.
- Uma divisão não terminante é arredondada pelo contexto antes da apresentação.
- A extração de `.valor` reduz a proteção dimensional oferecida pelos tipos.
- Widgets Streamlit baseados em `float` não preservam necessariamente a forma
  textual original digitada.
- Gráficos não possuem guarda local explícita de finitude/faixa antes de
  converter para `float`.
- Escalas visuais atuais podem ocultar casas decimais de potência ou tensão.
- O Ledger ainda não implementa o contrato completo de arredondamento.
- Novas regras normativas de arredondamento não possuem fonte parametrizada e
  permanecem bloqueadas.

## Decisões confirmadas

- `Decimal` e canônico no domínio.
- Cada Value Object tem uma unidade canônica.
- Grandezas incompatíveis não devem ser combinadas.
- Cálculos não recebem arredondamento meramente visual.
- Arredondamento visual fica na apresentação.
- Regras normativas futuras exigem fonte e versão próprias.
- O Ledger futuro deve registrar origem, cálculo e apresentação separadamente.
- `float` fica restrito a adaptadores necessários.
- Pint não será adicionado agora.

## Decisões pendentes

- contexto Decimal explícito por algoritmo;
- evolução do schema do Ledger;
- validação local antes de converter gráficos para `float`;
- preservação lexical de entradas Streamlit;
- política versionada de casas de apresentação;
- novos Value Objects para grandezas ainda representadas por `Decimal` cru.

## Escopo preservado

Não houve alteração em `src/`, `tests/`, `pyproject.toml`, `uv.lock`, cálculo,
regra normativa, interface, JSON, CSV, gráfico, relatório gerado, dependência,
CI ou deploy. Revisão humana, commit, push e merge permanecem pendentes.
