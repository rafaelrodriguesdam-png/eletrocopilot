# Baseline oficial do MVP pós-Fase 23J

## Controle

| Campo | Valor |
| --- | --- |
| Projeto | EletroCopilot |
| Natureza | MVP acadêmico de apoio a projetos elétricos residenciais |
| Corte documental | 2 de agosto de 2026 |
| Base Git observada | `1cdfb82` — merge da Fase 23J |
| Política residencial | `EletroCopilot NBR5410 residencial MVP v0.10` |
| Estado do ruleset | `DRAFT` |
| Schema JSON público | `1.0` |
| Exposição atual | Repositório público e beta pública no Streamlit Community Cloud |
| URL da beta | `https://eletrocopilot-beta.streamlit.app` |

Esta baseline prevalece sobre descrições antigas de escopo e exposição. Os
documentos históricos permanecem úteis para explicar a evolução, mas não devem
ser usados isoladamente como retrato do estado atual.

## Propósito

O EletroCopilot organiza dados, executa cálculos determinísticos já
implementados, registra rastreabilidade e apresenta resultados preliminares.

Ele não substitui profissional habilitado, não produz projeto executivo
completo e não declara conformidade integral com normas técnicas.

A futura IA deverá atuar apenas como camada de interpretação e explicação. Ela
não poderá alterar números, escolher componentes ou inventar regras.

## Capacidades implementadas

- cadastro, edição e remoção de ambientes;
- cadastro, edição e remoção de cargas específicas;
- previsão mínima de iluminação no escopo residencial suportado;
- previsão de tomadas de uso geral no escopo suportado;
- agregação de cargas específicas declaradas;
- divisão lógica preliminar de circuitos;
- segregação entre `CIR-TUG-GER-01` e `CIR-TUG-CS-01`;
- corrente aparente preliminar por circuito;
- preparação de critérios de instalação para condutores;
- bloqueio explícito do dimensionamento de condutores sem dados autorizados;
- Calculation Ledger;
- memorial preliminar em Markdown;
- lista inicial e preliminar de materiais;
- relatório consolidado em Markdown;
- gráficos;
- exportação CSV;
- importação e exportação local em JSON;
- JSON Schema público Draft 2020-12;
- compatibilidade e rejeição de versões desconhecidas;
- casos de referência internos;
- `RulesetManifest`;
- fingerprints reproduzíveis;
- interface Streamlit local e beta pública;
- CI com Black, Ruff, MyPy, Pytest e MkDocs.

## Capacidades parciais

### Cobertura normativa

A aplicação implementa somente um subconjunto rastreável das regras usadas no
MVP. Não existe declaração de cobertura integral da ABNT NBR 5410.

### Divisão de circuitos

Os circuitos são agrupamentos lógicos preliminares. A Fase 23J separou ambientes
gerais do grupo cozinha/serviço, mas não executa a divisão final condicionada a
proteções, condutores, queda de tensão, continuidade de serviço ou demais
critérios completos.

### Corrente aparente

A corrente é calculada a partir da potência aparente e da tensão resolvida pelo
fluxo atual. O sistema de alimentação, a ligação e as fases ainda não foram
modelados integralmente.

### Materiais

A lista atual representa pontos, cargas, circuitos e bloqueios. Ela não é uma
lista executiva de compra e não contém todos os componentes finais.

### Condutores

Os critérios de instalação podem ser preparados, mas a política padrão continua
bloqueada sem parametrização oficial ou licenciada.

## Capacidades não implementadas ou bloqueadas

- sistema de alimentação;
- ligação fase-neutro ou fase-fase;
- seleção e balanceamento de fases;
- demanda da entrada;
- condutores finais;
- condutor de proteção e neutro dimensionados;
- disjuntores;
- coordenação cabo-proteção;
- capacidade de interrupção;
- corrente presumida de curto-circuito;
- DR e RCBO;
- DPS;
- queda de tensão;
- dimensionamento de eletrodutos;
- aterramento completo;
- quadro de cargas executivo;
- diagrama unifilar;
- planta elétrica automática;
- PDF;
- IA integrada;
- banco de dados;
- autenticação;
- colaboração em nuvem;
- orçamento e marketplace.

## Fontes e propriedade intelectual

Normas técnicas licenciadas e documentos privados não devem ser versionados no
GitHub. O repositório pode armazenar:

- código e título da fonte;
- edição e vigência;
- referência de cláusula;
- paráfrase curta;
- interpretação interna;
- identificador da política;
- evidências de teste;
- hash de uma cópia legal mantida fora do repositório, quando apropriado.

O texto integral e as tabelas protegidas não devem ser reproduzidos.

## Beta pública

A beta pública:

- não possui banco de dados ou autenticação própria;
- mantém os dados na sessão do Streamlit;
- deve ser usada apenas com dados fictícios;
- pode perder dados quando a sessão é encerrada ou reiniciada;
- não oferece SLA;
- não deve ser usada como base única para execução de instalação;
- pode ser suspensa diante de risco, falha ou manutenção.

## Fonte de verdade

A ordem de precedência documental é:

1. código e testes na `main`;
2. ADRs e documentos de fase integrados;
3. esta baseline;
4. matriz normativa;
5. roadmap atual;
6. dossiês e conversas históricas.

Quando houver divergência, a inconsistência deve ser registrada e corrigida em
branch própria.

## Próximo gate

A Fase 24A só deve começar após a Fase 23K estruturar:

- achados normativos verificáveis;
- estados de revisão;
- caso de uso central;
- DTOs somente leitura;
- matriz de cobertura;
- apresentação das hipóteses, limitações e bloqueios;
- concordância entre motor, Ledger, relatório e interface.
