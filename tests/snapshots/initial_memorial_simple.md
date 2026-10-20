# Memorial descritivo e de cálculo preliminar

## 1. Identificação do projeto

- Nome: Casa Memorial.
- Tipo: Residencial.
- Tensão padrão: 127 V.
- Norma de referência: ABNT NBR 5410.
- Edição: 2004.
- Versão corrigida: 2008.

## 2. Escopo, premissas e responsabilidade

- O EletroCopilot é um copiloto técnico para organização e rastreabilidade de cálculos determinísticos. Ele não substitui validação profissional.
- Validação profissional é obrigatória.
- Este memorial não afirma conformidade completa com a NBR 5410.
- Dados normativos protegidos não são copiados no código; condutores permanecem bloqueados sem parametrização oficial/licenciada.
- PDF, IA, banco de dados e interface não são executados por esta renderização.
- Disjuntores, queda de tensão, DR, DPS e eletrodutos não foram dimensionados.

## 3. Ambientes e cargas cadastradas

| Ambiente | Tipo | Área | Perímetro |
| --- | --- | --- | --- |
| Sala | Sala | 12,00 m² | 14,00 m |
| Cozinha | Cozinha | 9,00 m² | 12,00 m |

### Cargas específicas/TUE

| Carga | Ambiente | Tipo | Potência unitária | Quantidade | Potência total | Tensão |
| --- | --- | --- | --- | --- | --- | --- |
| Forno eletrico | Cozinha | TUE | 2.200 VA | 1 | 2.200 VA | 220 V |

## 4. Previsão de carga por ambiente

| Ambiente | Iluminação | Tomadas de uso geral | Potência TUG | Cargas específicas | Total |
| --- | --- | --- | --- | --- | --- |
| Sala | 160 VA | 3 pontos | 300 VA | Não declarada | 460 VA |
| Cozinha | 100 VA | 4 pontos | 1.900 VA | 2.200 VA | 4.200 VA |

### Origem dos pontos de tomada

| Ambiente | Mínimo estimado | Origem da quantidade usada | Justificativa de analogia |
| --- | --- | --- | --- |
| Sala | 3 | Mínima estimada | Não informada |
| Cozinha | 4 | Mínima estimada | Não informada |

O total do grupo abrangido contém quantidades mínimas estimadas; não corresponde a uma declaração completa dos pontos físicos previstos.

A política do MVP adota automaticamente o critério alternativo de potência quando o total abrangido excede seis pontos. O cálculo isolado de um ambiente não conhece esse total. Unidades de cargas TUG legadas não são convertidas em pontos físicos.

- Potência aparente total prevista: 4.660 VA.

## 5. Circuitos preliminares

Os circuitos abaixo representam agrupamento lógico preliminar. Eles não são materiais físicos e não definem cabo, proteção ou queda de tensão.

| Circuito | Tipo | Ambientes | Potência prevista |
| --- | --- | --- | --- |
| CIR-ILU-01 | Iluminação | Sala, Cozinha | 260 VA |
| CIR-TUG-GER-01 | Tomadas de uso geral | Sala | 300 VA |
| CIR-TUG-CS-01 | Tomadas de uso geral | Cozinha | 1.900 VA |
| CIR-ESP-01 | Uso específico | Cozinha | 2.200 VA |

## 6. Correntes calculadas

A corrente aparente foi calculada para os circuitos preliminares já listados. Esta etapa não escolhe proteção, condutor ou eletroduto.

| Circuito | Potência | Tensão | Corrente | Origem da tensão |
| --- | --- | --- | --- | --- |
| CIR-ILU-01 | 260 VA | 127 V | 2,05 A | Tensão definida pelo projeto |
| CIR-TUG-GER-01 | 300 VA | 127 V | 2,36 A | Tensão definida pelo projeto |
| CIR-TUG-CS-01 | 1.900 VA | 127 V | 14,96 A | Tensão definida pelo projeto |
| CIR-ESP-01 | 2.200 VA | 220 V | 10,00 A | Tensão definida pelas cargas associadas |

## 7. Situação dos condutores

Seção do condutor: não dimensionada.
Seleção bloqueada até que os critérios e dados normativos necessários estejam disponíveis e validados.

### Critérios de instalação registrados

| Circuito | Material | Isolação | Método | Condutores carregados | Tipo de instalação | Temperatura |
| --- | --- | --- | --- | --- | --- | --- |
| CIR-ILU-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |
| CIR-TUG-GER-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |
| CIR-TUG-CS-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |
| CIR-ESP-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |

### Bloqueios de dimensionamento

| Circuito | Status | Motivo | Mensagem |
| --- | --- | --- | --- |
| CIR-ILU-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-GER-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-CS-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-ESP-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |

## 8. Hipóteses e limitações

### Hipóteses adotadas

- O MVP calcula previsão de carga residencial com pontos TUG declarados ou mínimos estimados.
- O posicionamento físico de tomadas não é modelado nesta fase; a equipe de projeto deve verificar as duas tomadas de corrente sobre a bancada da pia.
- Restricoes de zonas de banheiro, bancadas e uniformidade de distribuição devem ser verificadas pelo projetista fora do algoritmo desta fase.
- Varandas sempre recebem uma tomada mínima no MVP; exceções construtivas não são modeladas.
- Ambientes classificados como OUTRO ou GARAGEM usam regra geral por área e perímetro.
- Cozinha, copa, copa-cozinha, área de serviço e lavanderia formam um grupo funcional de política; isso não os classifica genericamente como molhados.
- A categoria cozinha-área de serviço é explícita. O uso de 'Análogo ao grupo cozinha/serviço' depende de classificação manual do projetista e adota o grupo funcional de cozinha e serviço.
- OUTRO permanece uma categoria de compatibilidade e exige revisão manual do projetista para confirmar que a regra geral é adequada.
- O total de pontos TUG previsto inclui os mínimos e representa pontos físicos, não modulos nem unidades de carga. Sem declaração, a origem permanece estimada.
- A política interna aplica automáticamente a alternativa de potência acima de seis pontos abrangidos; não oferece seleção entre os critérios nesta fase.
- Ambientes analogos exigem justificativa manual rastreavel. Total de pontos explicito e cargas TUG legadas no mesmo ambiente exigem reconciliacao manual.
- Cargas de uso especifico são declaradas pelo projetista em VA no MVP.
- O MVP não converte W para VA automáticamente, pois isso exigiria fator de potência explícitamente informado e validado.
- A divisão de circuitos da Fase 4 usa agrupamento lógico inicial: iluminação separada de TUG e cada carga específica declarada em circuito próprio.
- A corrente da Fase 5 e calculada como corrente aparente a partir de VA e tensão nominal em V.
- A tensão do circuito e escolhida por prioridade: tensão direta do circuito, tensão declarada nas cargas associadas e tensão padrão do projeto.
- A Fase 6 apenas coleta critérios de instalação para condutores; capacidade de condução, fatores de correção e seção mínima permanecem pendentes.
- A Fase 7 implementa mecanismo de seleção preliminar, mas a política padrão permanece bloqueada ate receber dados oficiais/licenciados parametrizados.
- A Fase 8 estrutura a parametrização de condutores, mas não inclui valores de tabelas normativas oficiais.
- A Fase 8.5 exige metadados, critérios suportados e fonte rastreavel para qualquer conjunto parametrizado de condutores.
- A fonte normativa adotada como referência técnica do MVP é a ABNT NBR 5410:2004 Versão Corrigida:2008.

### Limitações do MVP

- A NBR 5410 completa não está implementada.
- A Fase 7 não seleciona condutores em modo profissional sem tabela oficial parametrizada; não seleciona disjuntores e não calcula queda de tensão.
- Cargas específicas são apenas somadas como potência aparente declarada.
- Demandas, simultaneidade e critérios de circuito dedicado permanecem fora do escopo desta fase.
- A quantidade de circuitos de iluminação e TUG não é otimizada por corrente ou queda de tensão nesta fase.
- A previsão mínima de TUG ainda não modela as duas tomadas de corrente sobre a bancada da pia; a alternativa de potência acima de seis pontos é aplicada na previsão do projeto, mas não no cálculo isolado de ambiente.
- Corrente calculada não implica escolha automática de proteção, condutor, DR, DPS ou eletroduto.
- Material, isolação, método de instalação, número de condutores carregados, temperatura e agrupamento são armazenados sem aplicar tabelas normativas.
- Selecoes demonstrativas exigem política marcada como não profissional e habilitação explícita no algoritmo.
- A Fase 8 não declara conformidade profissional de dimensionamento de condutores sem dados oficiais/licenciados completos e rastreáveis.
- A Fase 8.5 não carrega dados reais da NBR 5410 no código produtivo e não habilita uso profissional com dados demonstrativos.
- O registro da fonte normativa não autoriza cópia de tabelas completas, versionamento do PDF da norma ou declaração de conformidade integral.

## 9. Conclusão preliminar

O memorial organiza os resultados determinísticos disponíveis para revisão técnica. A entrega ainda não representa projeto executivo nem substitui validação profissional.

## Apêndice A - Referências internas

- ECOP-SPECIFIC-LOAD-TOTAL: Agregação de potência aparente de cargas específicas declaradas (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-LOAD-FORECAST-AGGREGATION: Agregação das parcelas da previsão de carga do ambiente (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-PROJECT-LOAD-FORECAST-AGGREGATION: Agregação das previsões de carga dos ambientes do projeto (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING: Agrupamento lógico inicial de circuitos residenciais (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CIRCUIT-APPARENT-CURRENT: Cálculo determinístico de corrente aparente por circuito (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CONDUCTOR-SIZING-PREPARATION: Preparação de critérios de instalação para dimensionamento futuro (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CONDUCTOR-PRELIMINARY-SIZING: Seleção preliminar parametrizada de seção de condutor (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE: Governança de parametrização oficial para condutores (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).
- ECOP-NORMATIVE-SOURCE-REGISTRATION: Registro da fonte normativa de referência do MVP (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.13).

## Apêndice B - Calculation Ledger

O Calculation Ledger abaixo preserva entradas, fórmulas, regras internas, resultados e justificativas técnicas dos cálculos determinísticos.

### Previsão de carga - Casa Memorial

- Passo: Potencia total prevista do projeto.
  - Fórmula: `P_projeto = soma(P_ambiente_i)`.
  - Resultado: 4.660 VA.
  - Regras/referências: ECOP-PROJECT-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A previsão de carga do projeto soma as previsões de cada ambiente; não ha divisão de circuitos nesta fase.

### Previsão de carga - Sala

- Passo: Potencia mínima de iluminação.
  - Fórmula: `n_blocos = floor(max(A - A_base, 0) / A_bloco); P_iluminacao = P_base + n_blocos * P_adicional`.
  - Resultado: 160 VA.
  - Regras/referências: NBR5410-9.5.2.1.2.
  - Justificativa: A potência mínima de iluminação foi calculada a partir da área do ambiente e dos parametros normativos configurados.
- Passo: Quantidade mínima de TUG.
  - Fórmula: `Q_tug = ceil(perimetro / passo_geral)`.
  - Resultado: 3,00 pontos.
  - Regras/referências: NBR5410-9.5.2.2.1.
  - Justificativa: A quantidade mínima de TUG foi calculada pelo critério perímetro_geral, selecionado pela classificacao funcional do ambiente.
- Passo: Potencia mínima de TUG.
  - Fórmula: `P_tug = Q_tug * P_padrao`.
  - Resultado: 300 VA.
  - Regras/referências: NBR5410-9.5.2.2.2.
  - Justificativa: A potência mínima de TUG foi calculada a partir da quantidade mínima de pontos e da classificacao do ambiente.
- Passo: Potencia mínima total do ambiente.
  - Fórmula: `P_total = P_iluminacao + P_tug`.
  - Resultado: 460 VA.
  - Regras/referências: ECOP-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A potência total mínima do ambiente soma as parcelas de iluminação, tomadas de uso geral e cargas específicas declaradas quando existirem.

### Previsão de carga - Cozinha

- Passo: Potencia mínima de iluminação.
  - Fórmula: `n_blocos = floor(max(A - A_base, 0) / A_bloco); P_iluminacao = P_base + n_blocos * P_adicional`.
  - Resultado: 100 VA.
  - Regras/referências: NBR5410-9.5.2.1.2.
  - Justificativa: A potência mínima de iluminação foi calculada a partir da área do ambiente e dos parametros normativos configurados.
- Passo: Quantidade mínima de TUG.
  - Fórmula: `Q_tug = ceil(perimetro / passo_cozinha_servico)`.
  - Resultado: 4,00 pontos.
  - Regras/referências: NBR5410-9.5.2.2.1.
  - Justificativa: A quantidade mínima de TUG foi calculada pelo critério perímetro_cozinha_serviço, selecionado pela classificacao funcional do ambiente.
- Passo: Potencia mínima de TUG.
  - Fórmula: `P_tug = Q_maior * P_maior + Q_padrao * P_padrao; Q_maior = min(Q_tug, limite_maior)`.
  - Resultado: 1.900 VA.
  - Regras/referências: NBR5410-9.5.2.2.2.
  - Justificativa: A potência mínima de TUG foi calculada a partir da quantidade mínima de pontos e da classificacao do ambiente.
- Passo: Potencia total da carga específica - Forno eletrico.
  - Fórmula: `P_carga_total = P_unitaria * quantidade`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-SPECIFIC-LOAD-TOTAL.
  - Justificativa: A carga específica foi tratada como dado declarado pelo projetista; não houve conversão automática de W para VA.
- Passo: Potencia total de cargas específicas.
  - Fórmula: `P_especificas = soma(P_carga_total_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-SPECIFIC-LOAD-TOTAL.
  - Justificativa: A potência total de cargas específicas soma as potências totais de cada carga TUE ou equipamento especifico informado.
- Passo: Potencia mínima total do ambiente.
  - Fórmula: `P_total = P_iluminacao + P_tug + P_especificas`.
  - Resultado: 4.200 VA.
  - Regras/referências: ECOP-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A potência total mínima do ambiente soma as parcelas de iluminação, tomadas de uso geral e cargas específicas declaradas quando existirem.

### Divisão lógica de circuitos - Casa Memorial

- Passo: Circuito sugerido CIR-ILU-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de iluminação separado dos circuitos de tomadas. Nestá fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou proteção.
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
  - Justificativa: Circuito lógico próprio para carga de uso especifico ou equipamento especifico declarado. A Fase 4 não verifica corrente, cabo, proteção ou queda de tensão.
- Passo: Resumo da divisão lógica de circuitos.
  - Fórmula: `P_circuitos_total = soma(P_circuito_i)`.
  - Resultado: 4.660 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Resumo da organização lógica dos circuitos sugeridos. Esta etapa não dimensiona condutores, dispositivos de proteção ou queda de tensão.

### Circuito sugerido - CIR-ILU-01

- Passo: Circuito sugerido CIR-ILU-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de iluminação separado dos circuitos de tomadas. Nestá fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou proteção.

### Circuito sugerido - CIR-TUG-GER-01

- Passo: Circuito sugerido CIR-TUG-GER-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 300 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico preliminar de tomadas dos ambientes gerais, separado do grupo funcional de cozinha e serviço. Ainda não há verificação de corrente, proteção, condutor ou queda de tensão.

### Circuito sugerido - CIR-TUG-CS-01

- Passo: Circuito sugerido CIR-TUG-CS-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 1.900 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico preliminar exclusivo para tomadas do grupo funcional de cozinha e serviço, sem mistura com ambientes gerais. Ainda não há verificação de corrente, proteção, condutor, DR ou queda de tensão.

### Circuito sugerido - CIR-ESP-01

- Passo: Circuito sugerido CIR-ESP-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico próprio para carga de uso especifico ou equipamento especifico declarado. A Fase 4 não verifica corrente, cabo, proteção ou queda de tensão.

### Correntes aparentes dos circuitos - Casa Memorial

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,05 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-TUG-GER-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,36 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-TUG-CS-01.
  - Fórmula: `I = S / U`.
  - Resultado: 14,96 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Fórmula: `I = S / U`.
  - Resultado: 10,00 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

### Corrente aparente - CIR-ILU-01

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,05 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

### Corrente aparente - CIR-TUG-GER-01

- Passo: Corrente aparente do circuito CIR-TUG-GER-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,36 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

### Corrente aparente - CIR-TUG-CS-01

- Passo: Corrente aparente do circuito CIR-TUG-CS-01.
  - Fórmula: `I = S / U`.
  - Resultado: 14,96 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

### Corrente aparente - CIR-ESP-01

- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Fórmula: `I = S / U`.
  - Resultado: 10,00 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

### Preparação para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ILU-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-TUG-GER-01

- Passo: Preparação dos dados de instalação para o circuito CIR-TUG-GER-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-TUG-CS-01

- Passo: Preparação dos dados de instalação para o circuito CIR-TUG-CS-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ESP-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ILU-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-TUG-GER-01

- Passo: Preparação dos dados de instalação para o circuito CIR-TUG-GER-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-TUG-CS-01

- Passo: Preparação dos dados de instalação para o circuito CIR-TUG-CS-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

### Preparação para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ESP-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.
