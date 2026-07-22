# Fase 23E - Piloto controlado de testes baseados em propriedades

## Objetivo

Avaliar o Hypothesis como complemento aos testes tradicionais do EletroCopilot,
usando poucas propriedades matemáticas e estruturais importantes. A fase não
altera o código de produção, não cria regra elétrica ou normativa e não substitui
casos de fronteira, regressões, AppTests ou exemplos técnicos explícitos.

## Dependência controlada

O Hypothesis foi incluído somente no grupo de desenvolvimento:

- requisito declarado: `hypothesis>=6.0,<7.0`;
- versão resolvida: `6.158.1`;
- dependência transitiva nova: `sortedcontainers==2.4.0`;
- versões removidas ou atualizadas: nenhuma.

O lockfile passou de 85 para 87 pacotes. A comparação programática antes e
depois confirmou que apenas Hypothesis e sua dependência transitiva
indispensável foram adicionados.

## Estratégias

As estratégias compartilhadas ficam em `tests/property_based/strategies.py` e
constroem:

- `Decimal` positivo, finito e aceito por `validate_positive_safe_decimal`;
- quantidade inteira de 1 até `MAX_LOAD_QUANTITY`;
- potência, tensão, área e perímetro positivos e computacionalmente seguros;
- TUEs e equipamentos específicos com tensão opcional;
- listas de uma a cinco cargas;
- projetos com um ambiente e até três cargas para JSON;
- projetos com uma ou duas cargas para o fluxo completo.

Os coeficientes e escalas são limitados a partir das constantes importadas de
`domain.numeric_safety`. As faixas são envelopes de teste computacional, não
limites de projeto e não requisitos da ABNT NBR 5410. Nenhuma estratégia usa
`float`, `random`, `strategy.example()` ou seed global.

## Propriedades implementadas

### Ordem das cargas

Quarenta exemplos verificam que inverter a ordem de cargas específicas válidas
não altera a potência total, a quantidade total nem o conteúdo técnico do
Calculation Ledger. Identificadores, timestamps e ordem visual não fazem parte
da comparação.

### Round-trip JSON

Quarenta projetos pequenos percorrem exportação canônica, importação e nova
exportação. O teste preserva projeto, tensão, critérios, ambiente, área,
perímetro, cargas, potência, quantidade, tensão opcional e enums. Também
confirma `schema_version` 1.0 e representação decimal textual no JSON canônico.

### Resultados finitos e limitados

Vinte projetos percorrem o flow real, agregação, previsão, circuitos, corrente,
ledgers, round-trip JSON, quatro CSVs, quatro adaptadores de gráficos e três
relatórios Markdown. O teste confirma que os `Decimal` e `float` observados são
finitos e que as saídas textuais permanecem dentro de limites defensivos do
próprio teste.

## Execução e desempenho

O teste focado final executou três funções de teste e 100 exemplos válidos em
3,94 segundos de tempo total do comando. As fases de geração informadas pelo
Hypothesis consumiram aproximadamente 0,57 segundo, além de 0,04 segundo para
reutilizar um exemplo salvo durante a investigação do deadline.

Na primeira suíte completa, um exemplo do fluxo representativo levou 259,68 ms
na execução inicial e 17,18 ms na repetição. O Hypothesis classificou a variação
como `FlakyFailure` do deadline padrão de 200 ms; a execução terminou com 836
testes aprovados e essa única falha de tempo. Como a propriedade percorre flow,
JSON, CSV, quatro adaptadores de gráficos e três relatórios, somente esse teste
recebeu deadline de 500 ms. O deadline continua ativo e as outras duas
propriedades mantêm o padrão.

A suíte completa passou com 837 testes em 106,31 segundos. Em relação à
referência de 834 testes tradicionais, o piloto adicionou três funções Pytest.
Os 100 exemplos do Hypothesis são executados dentro dessas três funções e não
são contados pelo Pytest como casos separados. A comparação de tempo fica
limitada ao ambiente local e à variabilidade já observada no primeiro acesso
aos adaptadores.

## Ocorrências do piloto

A primeira coleta falhou porque o teste usava `tests.property_based` como pacote,
mas `tests/` não é um pacote importável nesta configuração. O import foi
corrigido para relativo dentro de `tests/property_based`. Não houve
contraexemplo matemático nem alteração no produto. A primeira suíte completa
também revelou a variação de tempo descrita acima, sem falha funcional.

## Riscos e limitações

- O piloto cobre três propriedades, não todo o espaço de regras do sistema.
- As estruturas são pequenas para preservar o tempo de CI.
- A invariância testada usa reversão, não todas as permutações possíveis.
- Os limites textuais dos testes são guardas de regressão, não contratos
  normativos.
- Os testes dependem dos modelos Streamlit puros, mas não abrem navegador.
- As propriedades não substituem exemplos normativos conhecidos nem revisão
  profissional.

## Decisão

Ampliar Hypothesis gradualmente somente onde houver invariantes claros e baratos
de executar, mantendo os testes tradicionais. Próximos candidatos devem ser
avaliados em fases próprias, com orçamento de execução e sem duplicar o motor no
teste. Não há justificativa, neste momento, para adicionar Pint ou um perfil
global complexo do Hypothesis.

## Escopo preservado

Nenhum arquivo em `src/` foi alterado. A fase não modificou domínio, Streamlit,
motor, relatórios, schemas, cálculos, regras normativas ou dependências de
produção.
