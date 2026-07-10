# Pacote Consolidado de Relatórios

## Projeto

- Nome: Casa Relatorios.
- Tipo: Residencial.
- Gerado em: 2026-07-10T12:00:00+00:00.

## Avisos de Responsabilidade

- Pacote consolidado preliminar composto por memorial de cálculo inicial e lista de materiais inicial. Não substitui validação profissional e não representa relatório executivo definitivo.
- O EletroCopilot é um copiloto técnico para organização e rastreabilidade de cálculos determinísticos. Ele não substitui validação profissional.
- Dados normativos protegidos não são copiados no código; condutores permanecem bloqueados sem parametrização oficial/licenciada.
- Lista preliminar baseada apenas nos resultados determinísticos já calculados com segurança. Não substitui levantamento final, lista de compra definitiva ou validação profissional.
- A NBR 5410 completa não está implementada.
- Condutores seguem bloqueados sem dados oficiais/licenciados.
- Disjuntores, queda de tensão, PDF, IA e banco não foram implementados.

## Norma e Política Interna

- Norma: ABNT NBR 5410.
- Edição: 2004.
- Versão corrigida: 2008.
- Identificação: ABNT NBR 5410:2004 Versão Corrigida:2008.
- Uso: referência técnica do MVP.
- Limitação: não representa implementação completa da NBR 5410.
- Versão da política interna: EletroCopilot NBR5410 residencial MVP v0.9.

## Status de Bloqueios

| Identificação | Tipo | Status | Motivo | Mensagem |
| --- | --- | --- | --- | --- |
| CIR-ILU-01 | Condutor | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-01 | Condutor | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-ESP-01 | Condutor | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |

## Referências Internas

- ECOP-SPECIFIC-LOAD-TOTAL: Agregação de potência aparente de cargas específicas declaradas (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-LOAD-FORECAST-AGGREGATION: Agregação das parcelas da previsão de carga do ambiente (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-PROJECT-LOAD-FORECAST-AGGREGATION: Agregação das previsões de carga dos ambientes do projeto (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING: Agrupamento lógico inicial de circuitos residenciais (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-APPARENT-CURRENT: Cálculo determinístico de corrente aparente por circuito (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-SIZING-PREPARATION: Preparação de critérios de instalação para dimensionamento futuro (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PRELIMINARY-SIZING: Seleção preliminar parametrizada de seção de condutor (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE: Governança de parametrização oficial para condutores (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-NORMATIVE-SOURCE-REGISTRATION: Registro da fonte normativa de referência do MVP (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).

## Limitações do MVP

- A NBR 5410 completa não está implementada.
- A Fase 7 não seleciona condutores em modo profissional sem tabela oficial parametrizada; não seleciona disjuntores e não calcula queda de tensão.
- Cargas específicas são apenas somadas como potência aparente declarada.
- Demandas, simultaneidade e critérios de circuito dedicado permanecem fora do escopo desta fase.
- A quantidade de circuitos de iluminação e TUG não é otimizada por corrente ou queda de tensão nesta fase.
- Corrente calculada não implica escolha automática de proteção, condutor, DR, DPS ou eletroduto.
- Material, isolação, método de instalação, número de condutores carregados, temperatura e agrupamento são armazenados sem aplicar tabelas normativas.
- Selecoes demonstrativas exigem política marcada como não profissional e habilitação explícita no algoritmo.
- A Fase 8 não declara conformidade profissional de dimensionamento de condutores sem dados oficiais/licenciados completos e rastreáveis.
- A Fase 8.5 não carrega dados reais da NBR 5410 no código produtivo e não habilita uso profissional com dados demonstrativos.
- O registro da fonte normativa não autoriza cópia de tabelas completas, versionamento do PDF da norma ou declaração de conformidade integral.
- Cabos com bitola final dependem de dimensionamento futuro de condutores.
- Disjuntores e dispositivos de proteção dependem de fase futura específica.
- DR, DPS e eletrodutos não são dimensionados nesta fase.
- Quadro de distribuição não é dimensionado nesta fase.
- A lista não gera PDF, não usa IA, não acessa banco e não acessa interface.
- PDF não foi implementado.
- IA não executa cálculos de engenharia.
- Banco de dados e interface não são acessados por este pacote.
- Disjuntores e queda de tensão não foram implementados.
- DR, DPS, eletrodutos, diagrama unifilar e planta elétrica não foram implementados.
- Seleção final de cabos permanece pendente.

## Conteúdo Consolidado

## Memorial de Cálculo Inicial

### Avisos e Responsabilidade

- O EletroCopilot é um copiloto técnico para organização e rastreabilidade de cálculos determinísticos. Ele não substitui validação profissional.
- Validação profissional é obrigatória.
- Este memorial não afirma conformidade completa com a NBR 5410.
- PDF ainda não foi implementado.
- Dados normativos protegidos não são copiados no código; condutores permanecem bloqueados sem parametrização oficial/licenciada.

### Escopo do Documento

- Contrato textual para futuras saídas de PDF e interface.
- Não gera arquivos.
- Não usa IA para cálculos.
- Não acessa banco de dados.
- Não acessa interface.
- Não dimensiona disjuntores.
- Não calcula queda de tensão.
- Não implementa DR, DPS, eletrodutos, diagrama unifilar ou planta elétrica.

### Norma Base Adotada

- Norma: ABNT NBR 5410.
- Edição: 2004.
- Versão corrigida: 2008.
- Identificação: ABNT NBR 5410:2004 Versão Corrigida:2008.
- Uso: referência técnica do MVP.
- Limitação: não representa implementação completa da NBR 5410.

### Identificação do Projeto

- Nome: Casa Relatorios.
- Tipo: Residencial.
- Tensão padrão: 127 V.

### Ambientes

| Ambiente | Tipo | Área | Perímetro |
| --- | --- | --- | --- |
| Sala | Sala | 12,00 m² | 14,00 m |
| Cozinha | Cozinha | 9,00 m² | 12,00 m |

### Cargas Cadastradas

| Carga | Ambiente | Tipo | Potência unitária | Quantidade | Potência total | Tensão |
| --- | --- | --- | --- | --- | --- | --- |
| Forno eletrico | Cozinha | TUE | 2.200 VA | 1 | 2.200 VA | 220 V |

### Previsão de Carga

| Ambiente | Iluminação | TUG | Potência TUG | TUE/equipamentos | Total |
| --- | --- | --- | --- | --- | --- |
| Sala | 160 VA | 3 | 300 VA | Não declarada | 460 VA |
| Cozinha | 100 VA | 4 | 1.900 VA | 2.200 VA | 4.200 VA |

- Total do projeto: 4.660 VA.

### Divisão Lógica de Circuitos

| Circuito | Tipo | Ambientes | Potência |
| --- | --- | --- | --- |
| CIR-ILU-01 | Iluminação | Sala, Cozinha | 260 VA |
| CIR-TUG-01 | Tomadas de uso geral | Sala, Cozinha | 2.200 VA |
| CIR-ESP-01 | Uso específico | Cozinha | 2.200 VA |

### Corrente por Circuito

| Circuito | Potência | Tensão | Corrente | Origem da tensão |
| --- | --- | --- | --- | --- |
| CIR-ILU-01 | 260 VA | 127 V | 2,05 A | Tensão definida pelo projeto |
| CIR-TUG-01 | 2.200 VA | 127 V | 17,32 A | Tensão definida pelo projeto |
| CIR-ESP-01 | 2.200 VA | 220 V | 10,00 A | Tensão definida pelas cargas associadas |

### Condutores

#### Critérios de Instalação

| Circuito | Material | Isolação | Método | Condutores carregados | Tipo de instalação | Temperatura |
| --- | --- | --- | --- | --- | --- | --- |
| CIR-ILU-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |
| CIR-TUG-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |
| CIR-ESP-01 | Cobre | PVC | Eletroduto embutido | 2 condutores carregados | Interna | 30 °C |

#### Status do Dimensionamento

| Circuito | Status | Motivo | Mensagem |
| --- | --- | --- | --- |
| CIR-ILU-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-ESP-01 | Pendente | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |

### Hipóteses e Limitações

#### Hipóteses

- O MVP calcula apenas previsão mínima de carga residencial por ambiente.
- Posicionamento físico de tomadas não é modelado nesta fase.
- Restricoes de zonas de banheiro, bancadas e uniformidade de distribuição devem ser verificadas pelo projetista fora do algoritmo desta fase.
- Varandas sempre recebem uma tomada mínima no MVP; exceções construtivas não são modeladas.
- Ambientes classificados como OUTRO ou GARAGEM usam regra geral por área e perímetro.
- Cozinha, copa, copa-cozinha, área de serviço e lavanderia formam um grupo funcional de política; isso não os classifica genericamente como molhados.
- OUTRO permanece uma categoria de compatibilidade e exige revisão manual do projetista para confirmar que a regra geral é adequada.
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

#### Limitações do MVP

- A NBR 5410 completa não está implementada.
- A Fase 7 não seleciona condutores em modo profissional sem tabela oficial parametrizada; não seleciona disjuntores e não calcula queda de tensão.
- Cargas específicas são apenas somadas como potência aparente declarada.
- Demandas, simultaneidade e critérios de circuito dedicado permanecem fora do escopo desta fase.
- A quantidade de circuitos de iluminação e TUG não é otimizada por corrente ou queda de tensão nesta fase.
- Corrente calculada não implica escolha automática de proteção, condutor, DR, DPS ou eletroduto.
- Material, isolação, método de instalação, número de condutores carregados, temperatura e agrupamento são armazenados sem aplicar tabelas normativas.
- Selecoes demonstrativas exigem política marcada como não profissional e habilitação explícita no algoritmo.
- A Fase 8 não declara conformidade profissional de dimensionamento de condutores sem dados oficiais/licenciados completos e rastreáveis.
- A Fase 8.5 não carrega dados reais da NBR 5410 no código produtivo e não habilita uso profissional com dados demonstrativos.
- O registro da fonte normativa não autoriza cópia de tabelas completas, versionamento do PDF da norma ou declaração de conformidade integral.

### Referências Internas

- ECOP-SPECIFIC-LOAD-TOTAL: Agregação de potência aparente de cargas específicas declaradas (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-LOAD-FORECAST-AGGREGATION: Agregação das parcelas da previsão de carga do ambiente (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-PROJECT-LOAD-FORECAST-AGGREGATION: Agregação das previsões de carga dos ambientes do projeto (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING: Agrupamento lógico inicial de circuitos residenciais (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-APPARENT-CURRENT: Cálculo determinístico de corrente aparente por circuito (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-SIZING-PREPARATION: Preparação de critérios de instalação para dimensionamento futuro (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PRELIMINARY-SIZING: Seleção preliminar parametrizada de seção de condutor (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE: Governança de parametrização oficial para condutores (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-NORMATIVE-SOURCE-REGISTRATION: Registro da fonte normativa de referência do MVP (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).

### Rastreabilidade dos Cálculos

#### Previsão de carga - Casa Relatorios

- Passo: Potencia total prevista do projeto.
  - Fórmula: `P_projeto = soma(P_ambiente_i)`.
  - Resultado: 4.660 VA.
  - Regras/referências: ECOP-PROJECT-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A previsão de carga do projeto soma as previsões de cada ambiente; não ha divisão de circuitos nesta fase.

#### Previsão de carga - Sala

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

#### Previsão de carga - Cozinha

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

#### Divisão lógica de circuitos - Casa Relatorios

- Passo: Circuito sugerido CIR-ILU-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de iluminação separado dos circuitos de tomadas. Nestá fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou proteção.
- Passo: Circuito sugerido CIR-TUG-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de tomadas de uso geral separado de iluminação e cargas específicas. Nestá fase, as TUGs previstas são agrupadas em um circuito inicial sem verificacao de corrente ou queda de tensão.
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

#### Circuito sugerido - CIR-ILU-01

- Passo: Circuito sugerido CIR-ILU-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de iluminação separado dos circuitos de tomadas. Nestá fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou proteção.

#### Circuito sugerido - CIR-TUG-01

- Passo: Circuito sugerido CIR-TUG-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico de tomadas de uso geral separado de iluminação e cargas específicas. Nestá fase, as TUGs previstas são agrupadas em um circuito inicial sem verificacao de corrente ou queda de tensão.

#### Circuito sugerido - CIR-ESP-01

- Passo: Circuito sugerido CIR-ESP-01.
  - Fórmula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2.200 VA.
  - Regras/referências: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito lógico próprio para carga de uso especifico ou equipamento especifico declarado. A Fase 4 não verifica corrente, cabo, proteção ou queda de tensão.

#### Correntes aparentes dos circuitos - Casa Relatorios

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,05 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-TUG-01.
  - Fórmula: `I = S / U`.
  - Resultado: 17,32 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.
- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Fórmula: `I = S / U`.
  - Resultado: 10,00 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-ILU-01

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Fórmula: `I = S / U`.
  - Resultado: 2,05 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-TUG-01

- Passo: Corrente aparente do circuito CIR-TUG-01.
  - Fórmula: `I = S / U`.
  - Resultado: 17,32 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

#### Corrente aparente - CIR-ESP-01

- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Fórmula: `I = S / U`.
  - Resultado: 10,00 A.
  - Regras/referências: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potência total do circuito e da tensão nominal disponivel. Esta etapa não seleciona proteções ou condutores.

#### Preparação para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ILU-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase mm2.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparação para dimensionamento de condutor - CIR-TUG-01

- Passo: Preparação dos dados de instalação para o circuito CIR-TUG-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase mm2.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparação para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ESP-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase mm2.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparação para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ILU-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase mm2.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparação para dimensionamento de condutor - CIR-TUG-01

- Passo: Preparação dos dados de instalação para o circuito CIR-TUG-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase mm2.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparação para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparação dos dados de instalação para o circuito CIR-ESP-01.
  - Fórmula: `sem selecao de secao nesta fase`.
  - Resultado: Não calculada nesta fase mm2.
  - Regras/referências: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os critérios de instalação foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

## Lista de Materiais Inicial

### Avisos

- Lista preliminar baseada apenas nos resultados determinísticos já calculados com segurança. Não substitui levantamento final, lista de compra definitiva ou validação profissional.
- Esta lista não representa lista de compra definitiva.
- Cabos, proteções e eletrodutos dependem de fases futuras.
- A NBR 5410 completa não está implementada.
- PDF, IA, banco e interface não são usados nesta renderização.

### Projeto

- Nome: Casa Relatorios.
- Tipo: Residencial.

### Itens Preliminares

| Descrição | Tipo | Quantidade | Origem | Ambiente | Circuito | Observação |
| --- | --- | --- | --- | --- | --- | --- |
| Ponto lógico preliminar de iluminação - Sala | Ponto de iluminação | 1 ponto lógico | Previsão mínima de iluminação | Sala | - | Representa ambiente com previsão mínima de iluminação; não define quantidade final de luminárias ou comandos. |
| Ponto lógico preliminar de iluminação - Cozinha | Ponto de iluminação | 1 ponto lógico | Previsão mínima de iluminação | Cozinha | - | Representa ambiente com previsão mínima de iluminação; não define quantidade final de luminárias ou comandos. |
| Pontos mínimos de TUG - Sala | Ponto de TUG | 3 ponto | Previsão mínima de TUG | Sala | - | Quantidade mínima prevista; posicionamento físico e especificação final dos mecanismos permanecem pendentes. |
| Pontos mínimos de TUG - Cozinha | Ponto de TUG | 4 ponto | Previsão mínima de TUG | Cozinha | - | Quantidade mínima prevista; posicionamento físico e especificação final dos mecanismos permanecem pendentes. |
| Carga específica/TUE - Forno eletrico | Carga específica/TUE | 1 unidade | Carga declarada pelo usuário | Cozinha | - | Potência aparente total declarada: 2.200 VA. |
| Circuito sugerido CIR-ILU-01 (iluminação) | Circuito sugerido | 1 circuito sugerido | Divisão lógica de circuitos | - | CIR-ILU-01 | Potência total: 260 VA; corrente aparente: 2,05 A. Não define disjuntor, cabo ou eletroduto. |
| Circuito sugerido CIR-TUG-01 (Tomadas de uso geral) | Circuito sugerido | 1 circuito sugerido | Divisão lógica de circuitos | - | CIR-TUG-01 | Potência total: 2.200 VA; corrente aparente: 17,32 A. Não define disjuntor, cabo ou eletroduto. |
| Circuito sugerido CIR-ESP-01 (Uso específico) | Circuito sugerido | 1 circuito sugerido | Divisão lógica de circuitos | - | CIR-ESP-01 | Potência total: 2.200 VA; corrente aparente: 10,00 A. Não define disjuntor, cabo ou eletroduto. |

### Observações sobre Condutores

| Circuito | Motivo | Mensagem |
| --- | --- | --- |
| CIR-ILU-01 | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-TUG-01 | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |
| CIR-ESP-01 | Ausência de dados oficiais/licenciados parametrizados | política de dimensionamento preliminar não possui tabela de capacidade parametrizada. |

### Itens Pendentes

Itens abaixo não foram incluídos como materiais finais.

| Item | Motivo |
| --- | --- |
| Cabos com bitola final | dependem de dimensionamento final de condutores. |
| Disjuntores definitivos | dependem de fase futura de proteção. |
| DR e DPS | dependem de critérios ainda não implementados. |
| Eletrodutos | dependem de roteamento, ocupação e critérios futuros. |
| Quadro de distribuição dimensionado | depende de circuitos, proteções e reserva técnica futuros. |
| Dispositivos de proteção complementares | dependem de fases futuras de coordenação e segurança. |

### Limitações

- A NBR 5410 completa não está implementada.
- Cabos com bitola final dependem de dimensionamento futuro de condutores.
- Disjuntores e dispositivos de proteção dependem de fase futura específica.
- DR, DPS e eletrodutos não são dimensionados nesta fase.
- Quadro de distribuição não é dimensionado nesta fase.
- A lista não gera PDF, não usa IA, não acessa banco e não acessa interface.
