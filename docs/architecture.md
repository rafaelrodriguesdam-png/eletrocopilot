# Arquitetura

O EletroCopilot organiza a aplicação em camadas orientadas a casos de uso. A
interface coordena entradas e apresenta resultados; os cálculos e as regras
determinísticas permanecem no núcleo técnico.

## Camadas

- `presentation/streamlit`: interface multipágina, presenters e orquestração
  testável. Apresenta DTOs e resultados prontos, sem implementar cálculo
  elétrico.
- `application`: contratos, DTOs e casos de uso que coordenam o fluxo entre
  apresentação, domínio e núcleo técnico.
- `domain`: entidades, objetos de valor, enums e validações independentes de
  frameworks.
- `engineering`: cálculos determinísticos em Python, ledger e políticas
  técnicas. Inclui correntes por ligações suportadas, métricas por fase e
  sugestão/aplicação controlada de balanceamento.
- `standards`: políticas versionadas, proveniência e limites de cobertura. A
  existência dessa camada não significa conformidade completa com a
  ABNT NBR 5410.
- `infrastructure`: adaptadores concretos para relatórios, persistência local e
  integrações disponíveis.

## Fluxo e invariantes

Os casos de uso recebem entradas validadas, coordenam os cálculos e devolvem
resultados reproduzíveis. Presenters e renderizadores consomem esses resultados;
gráficos, CSV e relatórios não recalculam valores.

O JSON local persiste dados de entrada, não resultados derivados. A interface
não é fonte de regras elétricas. O balanceamento continua limitado às
topologias suportadas: a sugestão não se aplica sozinha, a aplicação exige
confirmação humana e os resultados anteriores são invalidados para nova
geração. Corrente trifásica, seleção final de condutores, proteções e queda de
tensão permanecem fora do escopo atual.

## Limite normativo

O projeto é um MVP acadêmico de apoio preliminar. Políticas implementadas e
testes de software não substituem a conferência das fontes normativas nem a
revisão profissional, e não autorizam alegação de conformidade integral.

