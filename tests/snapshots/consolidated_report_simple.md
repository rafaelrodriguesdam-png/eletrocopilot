# Relatório preliminar do projeto elétrico

## 1. Identificação do projeto

- Nome do projeto: Casa Relatorios.
- Gerado em: 10/07/2026 às 12:00 UTC.
- Tensão padrão: 127 V.
- Ambientes cadastrados: 2 ambientes.
- Cargas específicas/TUE cadastradas: 1 carga específica.
- Potência aparente total prevista: 4.660 VA.
- Circuitos preliminares: 4 circuitos.

## 2. Resumo executivo

Este documento reúne os resultados preliminares já calculados pelo EletroCopilot para apoiar revisão técnica do projeto.

- Foram cadastrados 2 ambientes e gerada a previsão de carga correspondente.
- A potência aparente total prevista é 4.660 VA.
- A divisão lógica gerou 4 circuitos preliminares.
- Condutores pendentes: 4 circuitos sem seção final dimensionada.

## 3. Premissas, escopo e limitações

- O EletroCopilot é um copiloto técnico e não substitui validação profissional.
- O relatório é preliminar e não representa projeto executivo pronto.
- Referência normativa: ABNT NBR 5410:2004, versão corrigida 2008.
- Versão da política interna: EletroCopilot NBR5410 residencial MVP v0.13.
- A NBR 5410 completa não está implementada.
- Dados normativos protegidos não são copiados no código.
- Condutores seguem bloqueados sem dados oficiais/licenciados completos e validados.
- Disjuntores, queda de tensão, DR, DPS e eletrodutos não foram dimensionados.
- PDF, IA, banco de dados, login e deploy não foram implementados por este relatório.

## 4. Ambientes e previsão de cargas

| Ambiente | Área | Perímetro | Iluminação | TUG | Potência TUG | Cargas específicas | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sala | 12,00 m² | 14,00 m | 160 VA | 3 pontos | 300 VA | Não declarada | 460 VA |
| Cozinha | 9,00 m² | 12,00 m | 100 VA | 4 pontos | 1.900 VA | 2.200 VA | 4.200 VA |

### Origem dos pontos de tomada

| Ambiente | Mínimo estimado | Origem da quantidade usada | Justificativa de analogia |
| --- | --- | --- | --- |
| Sala | 3 | Mínima estimada | Não informada |
| Cozinha | 4 | Mínima estimada | Não informada |

O total do grupo abrangido contém quantidades mínimas estimadas; não corresponde a uma declaração completa dos pontos físicos previstos.

A política do MVP adota automaticamente o critério alternativo de potência quando o total abrangido excede seis pontos. O cálculo isolado de um ambiente não conhece esse total. Unidades de cargas TUG legadas não são convertidas em pontos físicos.

## 5. Cargas específicas cadastradas

Tomada de Uso Específico (TUE) e equipamentos específicos são tratados como cargas declaradas pelo projetista.

| Ambiente | Equipamento | Tipo | Potência unitária | Quantidade | Potência total | Tensão |
| --- | --- | --- | --- | --- | --- | --- |
| Cozinha | Forno eletrico | TUE | 2.200 VA | 1 | 2.200 VA | 220 V |

## 6. Circuitos preliminares

Circuitos preliminares são agrupamentos lógicos de cargas. Eles não são materiais físicos de compra.

| Circuito | Descrição | Tipo | Ambientes ou cargas | Potência | Tensão | Corrente calculada | Situação do condutor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR-ILU-01 | Circuito preliminar de iluminação | Iluminação | Sala, Cozinha | 260 VA | 127 V | 2,05 A | Seção do condutor: não dimensionada |
| CIR-TUG-GER-01 | Circuito preliminar de tomadas de uso geral | Tomadas de uso geral | Sala | 300 VA | 127 V | 2,36 A | Seção do condutor: não dimensionada |
| CIR-TUG-CS-01 | Circuito preliminar de tomadas de uso geral | Tomadas de uso geral | Cozinha | 1.900 VA | 127 V | 14,96 A | Seção do condutor: não dimensionada |
| CIR-ESP-01 | Circuito preliminar de uso específico | Uso específico | Cozinha | 2.200 VA | 220 V | 10,00 A | Seção do condutor: não dimensionada |

## 7. Correntes calculadas

As correntes calculadas aparecem na tabela de circuitos preliminares para evitar repetição de linhas idênticas.
- 4 correntes de circuito registradas no Calculation Ledger.
- A corrente calculada não implica seleção automática de proteção, condutor, DR, DPS ou eletroduto.

## 8. Situação do dimensionamento de condutores

Seção do condutor: não dimensionada.
Seleção bloqueada até que os critérios e dados normativos necessários estejam disponíveis e validados.

| Circuito | Status | Motivo | Mensagem |
| --- | --- | --- | --- |
| CIR-ILU-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-GER-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-CS-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-ESP-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |

## 9. Levantamento preliminar de pontos, cargas e circuitos

### 9.1 Pontos previstos

- 2 pontos de iluminação.
- 7 pontos de tomada de uso geral.
- 1 ponto destinado a carga específica.

### 9.2 Cargas específicas

- 1 unidade - Forno eletrico (Cozinha).

### 9.3 Circuitos preliminares

- CIR-ILU-01: Circuito preliminar CIR-ILU-01 (iluminação).
- CIR-TUG-GER-01: Circuito preliminar CIR-TUG-GER-01 (tomadas de uso geral).
- CIR-TUG-CS-01: Circuito preliminar CIR-TUG-CS-01 (tomadas de uso geral).
- CIR-ESP-01: Circuito preliminar CIR-ESP-01 (uso específico).

### 9.4 Materiais ainda não quantificados

A quantificação de cabos, eletrodutos, caixas, proteções, quadros, conectores e acessórios não faz parte desta fase preliminar.

| Item | Motivo |
| --- | --- |
| Cabos com bitola final | dependem de dimensionamento final de condutores. |
| Disjuntores definitivos | dependem de fase futura de proteção. |
| DR e DPS | dependem de critérios ainda não implementados. |
| Eletrodutos | dependem de roteamento, ocupacao e criterios futuros. |
| Quadro de distribuicao dimensionado | depende de circuitos, protecoes e reserva tecnica futuros. |
| Dispositivos de proteção complementares | dependem de fases futuras de coordenação e segurança. |

## 10. Observações técnicas

- A Fase 7 não seleciona condutores em modo profissional sem tabela oficial parametrizada; não seleciona disjuntores e não calcula queda de tensão.
- Cargas específicas são apenas somadas como potência aparente declarada.
- Demandas, simultaneidade e critérios de circuito dedicado permanecem fora do escopo desta fase.
- A quantidade de circuitos de iluminação e TUG não é otimizada por corrente ou queda de tensão nesta fase.
- A previsão mínima de TUG ainda não modela as duas tomadas de corrente sobre a bancada da pia; a alternativa de potência acima de seis pontos é aplicada na previsão do projeto, mas não no cálculo isolado de ambiente.
- Corrente calculada não implica escolha automática de proteção, condutor, DR, DPS ou eletroduto.
- Material, isolação, método de instalação, número de condutores carregados, temperatura e agrupamento são armazenados sem aplicar tabelas normativas.
- Seleções demonstrativas exigem política marcada como não profissional e habilitação explícita no algoritmo.

## 11. Apêndice de rastreabilidade

Esta seção concentra identificadores internos, referências ECOP-* e Calculation Ledger para auditoria técnica.

### Referências internas

- ECOP-SPECIFIC-LOAD-TOTAL: Agregacao de potencia aparente de cargas especificas declaradas (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-LOAD-FORECAST-AGGREGATION: Agregacao das parcelas da previsao de carga do ambiente (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-PROJECT-LOAD-FORECAST-AGGREGATION: Agregacao das previsoes de carga dos ambientes do projeto (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING: Agrupamento logico inicial de circuitos residenciais (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CIRCUIT-APPARENT-CURRENT: Calculo deterministico de corrente aparente por circuito (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CONDUCTOR-SIZING-PREPARATION: Preparacao de criterios de instalacao para dimensionamento futuro (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CONDUCTOR-PRELIMINARY-SIZING: Selecao preliminar parametrizada de secao de condutor (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE: Governanca de parametrizacao oficial para condutores (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-NORMATIVE-SOURCE-REGISTRATION: Registro da fonte normativa de referencia do MVP (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).

### Calculation Ledger

#### Previsao de carga - Casa Relatorios

- Passo: Potencia total prevista do projeto.
  - Fórmula: `P_projeto = soma(P_ambiente_i)`.
  - Resultado: 4.660 VA.
  - Regras/referências: ECOP-PROJECT-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A previsão de carga do projeto soma as previsões de cada ambiente; não há divisão de circuitos nesta fase.

#### Previsao de carga - Sala

- Passo: Potencia minima de iluminacao.
  - Fórmula: `n_blocos = floor(max(A - A_base, 0) / A_bloco); P_iluminacao = P_base + n_blocos * P_adicional`.
  - Resultado: 160 VA.
  - Regras/referências: NBR5410-9.5.2.1.2.
  - Justificativa: A potencia minima de iluminacao foi calculada a partir da area do ambiente e dos parametros normativos configurados.
- Passo: Quantidade minima de TUG.
  - Fórmula: `Q_tug = ceil(perimetro / passo_geral)`.
  - Resultado: 3,00 pontos.
  - Regras/referências: NBR5410-9.5.2.2.1.
  - Justificativa: A quantidade minima de TUG foi calculada pelo criterio perimetro_geral, selecionado pela classificacao funcional do ambiente.
- Passo: Potencia minima de TUG.
  - Fórmula: `P_tug = Q_tug * P_padrao`.
  - Resultado: 300 VA.
  - Regras/referências: NBR5410-9.5.2.2.2.
  - Justificativa: A potencia minima de TUG foi calculada a partir da quantidade minima de pontos e da classificacao do ambiente.
- Passo: Potencia minima total do ambiente.
  - Fórmula: `P_total = P_iluminacao + P_tug`.
  - Resultado: 460 VA.
  - Regras/referências: ECOP-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A potência total mínima do ambiente soma as parcelas de iluminação, tomadas de uso geral e cargas específicas declaradas quando existirem.

#### Previsao de carga - Cozinha

- Passo: Potencia minima de iluminacao.
  - Fórmula: `n_blocos = floor(max(A - A_base, 0) / A_bloco); P_iluminacao = P_base + n_blocos * P_adicional`.
  - Resultado: 100 VA.
  - Regras/referências: NBR5410-9.5.2.1.2.
  - Justificativa: A potencia minima de iluminacao foi calculada a partir da area do ambiente e dos parametros normativos configurados.
- Passo: Quantidade minima de TUG.
  - Fórmula: `Pontos de TUG = arredondar para cima (perímetro / intervalo entre pontos)`.
  - Resultado: 4,00 pontos.
  - Regras/referências: NBR5410-9.5.2.2.1.
  - Justificativa: A quantidade minima de TUG foi calculada pelo criterio perimetro_cozinha_servico, selecionado pela classificacao funcional do ambiente.
- Passo: Potencia minima de TUG.
  - Fórmula: `P_tug = Q_maior * P_maior + Q_padrao * P_padrao; Q_maior = min(Q_tug, limite_maior)`.
  - Resultado: 1.900 VA.
  - Regras/referências: NBR5410-9.5.2.2.2.
  - Justificativa: A potencia minima de TUG foi calculada a partir da quantidade minima de pontos e da classificacao do ambiente.
- Passo: Potencia total da carga especifica - Forno eletrico.
  - Fórmula: `P_carga_total = P_unitaria * quantidade`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-SPECIFIC-LOAD-TOTAL.
  - Justificativa: A carga específica foi tratada como dado declarado pelo projetista; não houve conversão automática de W para VA.
- Passo: Potencia total de cargas especificas.
  - Fórmula: `Potência das cargas específicas = soma das potências totais de cada carga`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-SPECIFIC-LOAD-TOTAL.
  - Justificativa: A potência total de cargas específicas soma as potências totais de cada carga TUE ou equipamento específico informado.
- Passo: Potencia minima total do ambiente.
  - Fórmula: `P_total = P_iluminacao + P_tug + P_especificas`.
  - Resultado: 4.200 VA.
  - Regras/referências: ECOP-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A potência total mínima do ambiente soma as parcelas de iluminação, tomadas de uso geral e cargas específicas declaradas quando existirem.

#### Divisao logica de circuitos - Casa Relatorios

- Passo: Circuito sugerido CIR-ILU-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de iluminação separado dos circuitos de tomadas. Nesta fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou proteção.
- Passo: Circuito sugerido CIR-TUG-GER-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 300 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico preliminar de tomadas dos ambientes gerais, separado do grupo funcional de cozinha e serviço. Ainda não há verificação de corrente, proteção, condutor ou queda de tensão.
- Passo: Circuito sugerido CIR-TUG-CS-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 1.900 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico preliminar exclusivo para tomadas do grupo funcional de cozinha e serviço, sem mistura com ambientes gerais. Ainda não há verificação de corrente, proteção, condutor, DR ou queda de tensão.
- Passo: Circuito sugerido CIR-ESP-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico próprio para carga de uso específico ou equipamento específico declarado. A Fase 4 não verifica corrente, cabo, proteção ou queda de tensão.
- Passo: Resumo da divisao logica de circuitos.
  - Fórmula: `P_circuitos_total = soma(P_circuito_i)`.
  - Resultado: 4.660 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Resumo da organização lógica dos circuitos sugeridos. Esta etapa não dimensiona condutores, dispositivos de proteção ou queda de tensão.

#### Circuito sugerido - CIR-ILU-01

- Passo: Circuito sugerido CIR-ILU-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de iluminação separado dos circuitos de tomadas. Nesta fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou proteção.

#### Circuito sugerido - CIR-TUG-GER-01

- Passo: Circuito sugerido CIR-TUG-GER-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 300 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico preliminar de tomadas dos ambientes gerais, separado do grupo funcional de cozinha e serviço. Ainda não há verificação de corrente, proteção, condutor ou queda de tensão.

#### Circuito sugerido - CIR-TUG-CS-01

- Passo: Circuito sugerido CIR-TUG-CS-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 1.900 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico preliminar exclusivo para tomadas do grupo funcional de cozinha e serviço, sem mistura com ambientes gerais. Ainda não há verificação de corrente, proteção, condutor, DR ou queda de tensão.

#### Circuito sugerido - CIR-ESP-01

- Passo: Circuito sugerido CIR-ESP-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico próprio para carga de uso específico ou equipamento específico declarado. A Fase 4 não verifica corrente, cabo, proteção ou queda de tensão.

#### Correntes aparentes dos circuitos - Casa Relatorios

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,05 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-TUG-GER-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,36 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-TUG-CS-01.
  - Fórmula: `I = S / U`.
  - Resultado: 14,96 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Fórmula: `I = S / U`.
  - Resultado: 10,00 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-ILU-01

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,05 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-TUG-GER-01

- Passo: Corrente aparente do circuito CIR-TUG-GER-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,36 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-TUG-CS-01

- Passo: Corrente aparente do circuito CIR-TUG-CS-01.
  - Fórmula: `I = S / U`.
  - Resultado: 14,96 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-ESP-01

- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Fórmula: `I = S / U`.
  - Resultado: 10,00 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponível. Esta etapa não seleciona proteções ou condutores.

#### Preparacao para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ILU-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-TUG-GER-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-TUG-GER-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-TUG-CS-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-TUG-CS-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ESP-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ILU-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-TUG-GER-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-TUG-GER-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-TUG-CS-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-TUG-CS-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ESP-01.
  - Fórmula: `Sem seleção de seção nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.
