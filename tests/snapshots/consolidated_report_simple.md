# Pacote Consolidado de Relatorios

## Projeto

- Nome: Casa Relatorios.
- Tipo: residencial.
- Gerado em: 2026-07-10T12:00:00+00:00.

## Avisos de Responsabilidade

- Pacote consolidado preliminar composto por memorial de calculo inicial e lista de materiais inicial. Nao substitui validacao profissional e nao representa relatorio executivo definitivo.
- O EletroCopilot e um copiloto tecnico para organizacao e rastreabilidade de calculos deterministicos. Ele nao substitui validacao profissional.
- Dados normativos protegidos nao sao copiados no codigo; condutores permanecem bloqueados sem parametrizacao oficial/licenciada.
- Lista preliminar baseada apenas nos resultados deterministicos ja calculados com seguranca. Nao substitui levantamento final, lista de compra definitiva ou validacao profissional.
- A NBR 5410 completa nao esta implementada.
- Condutores seguem bloqueados sem dados oficiais/licenciados.
- Disjuntores, queda de tensao, PDF, IA, banco e interface nao foram implementados.

## Norma e Politica Interna

- Norma: ABNT NBR 5410.
- Edicao: 2004.
- Versao corrigida: 2008.
- Identificacao: ABNT NBR 5410:2004 Versao Corrigida:2008.
- Uso: referencia tecnica do MVP.
- Limitacao: nao representa implementacao completa da NBR 5410.
- Versao da politica interna: EletroCopilot NBR5410 residencial MVP v0.9.

## Status de Bloqueios

- CIR-ILU-01: tipo=condutor; status=bloqueado; motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..
- CIR-TUG-01: tipo=condutor; status=bloqueado; motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..
- CIR-ESP-01: tipo=condutor; status=bloqueado; motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..

## Referencias Internas

- ECOP-SPECIFIC-LOAD-TOTAL: Agregacao de potencia aparente de cargas especificas declaradas (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-LOAD-FORECAST-AGGREGATION: Agregacao das parcelas da previsao de carga do ambiente (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-PROJECT-LOAD-FORECAST-AGGREGATION: Agregacao das previsoes de carga dos ambientes do projeto (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING: Agrupamento logico inicial de circuitos residenciais (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-APPARENT-CURRENT: Calculo deterministico de corrente aparente por circuito (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-SIZING-PREPARATION: Preparacao de criterios de instalacao para dimensionamento futuro (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PRELIMINARY-SIZING: Selecao preliminar parametrizada de secao de condutor (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE: Governanca de parametrizacao oficial para condutores (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-NORMATIVE-SOURCE-REGISTRATION: Registro da fonte normativa de referencia do MVP (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).

## Limitacoes do MVP

- A NBR 5410 completa nao esta implementada.
- A Fase 7 nao seleciona condutores em modo profissional sem tabela oficial parametrizada; nao seleciona disjuntores e nao calcula queda de tensao.
- Cargas especificas sao apenas somadas como potencia aparente declarada.
- Demandas, simultaneidade e criterios de circuito dedicado permanecem fora do escopo desta fase.
- A quantidade de circuitos de iluminacao e TUG nao e otimizada por corrente ou queda de tensao nesta fase.
- Corrente calculada nao implica escolha automatica de protecao, condutor, DR, DPS ou eletroduto.
- Material, isolacao, metodo de instalacao, numero de condutores carregados, temperatura e agrupamento sao armazenados sem aplicar tabelas normativas.
- Selecoes demonstrativas exigem politica marcada como nao profissional e habilitacao explicita no algoritmo.
- A Fase 8 nao declara conformidade profissional de dimensionamento de condutores sem dados oficiais/licenciados completos e rastreaveis.
- A Fase 8.5 nao carrega dados reais da NBR 5410 no codigo produtivo e nao habilita uso profissional com dados demonstrativos.
- O registro da fonte normativa nao autoriza copia de tabelas completas, versionamento do PDF da norma ou declaracao de conformidade integral.
- Cabos com bitola final dependem de dimensionamento futuro de condutores.
- Disjuntores e dispositivos de protecao dependem de fase futura especifica.
- DR, DPS e eletrodutos nao sao dimensionados nesta fase.
- Quadro de distribuicao nao e dimensionado nesta fase.
- A lista nao gera PDF, nao usa IA, nao acessa banco e nao acessa interface.
- PDF nao foi implementado.
- IA nao executa calculos de engenharia.
- Banco de dados e interface nao sao acessados por este pacote.
- Disjuntores e queda de tensao nao foram implementados.
- DR, DPS, eletrodutos, diagrama unifilar e planta eletrica nao foram implementados.
- Selecao final de cabos permanece pendente.

## Conteudo Consolidado

## Memorial de Calculo Inicial

### Avisos e Responsabilidade

- O EletroCopilot e um copiloto tecnico para organizacao e rastreabilidade de calculos deterministicos. Ele nao substitui validacao profissional.
- Validacao profissional e obrigatoria.
- Este memorial nao afirma conformidade completa com a NBR 5410.
- PDF ainda nao foi implementado.
- Dados normativos protegidos nao sao copiados no codigo; condutores permanecem bloqueados sem parametrizacao oficial/licenciada.

### Escopo do Documento

- Contrato textual para futuras saidas de PDF e interface.
- Nao gera arquivos.
- Nao usa IA para calculos.
- Nao acessa banco de dados.
- Nao acessa interface.
- Nao dimensiona disjuntores.
- Nao calcula queda de tensao.
- Nao implementa DR, DPS, eletrodutos, diagrama unifilar ou planta eletrica.

### Norma Base Adotada

- Norma: ABNT NBR 5410.
- Edicao: 2004.
- Versao corrigida: 2008.
- Identificacao: ABNT NBR 5410:2004 Versao Corrigida:2008.
- Uso: referencia tecnica do MVP.
- Limitacao: nao representa implementacao completa da NBR 5410.

### Identificacao do Projeto

- Nome: Casa Relatorios.
- Tipo: residencial.
- Tensao padrao: 127 V.

### Ambientes

- Sala: tipo=sala, area=12 m2, perimetro=14 m.
- Cozinha: tipo=cozinha, area=9 m2, perimetro=12 m.

### Cargas Cadastradas

- Forno eletrico (Cozinha): tipo=tue, potencia unitaria=2200 VA, quantidade=1, potencia total=2200 VA, tensao=220 V.

### Previsao de Carga

- Sala: iluminacao=160 VA, TUG=3 ponto(s) / 300 VA, TUE/equipamentos=nao declarada, total=460 VA.
- Cozinha: iluminacao=100 VA, TUG=4 ponto(s) / 1900 VA, TUE/equipamentos=2200 VA, total=4200 VA.
- Total do projeto: 4660 VA.

### Divisao Logica de Circuitos

- CIR-ILU-01: tipo=iluminacao, ambientes=Sala, Cozinha, potencia=260 VA.
- CIR-TUG-01: tipo=tomadas_uso_geral, ambientes=Sala, Cozinha, potencia=2200 VA.
- CIR-ESP-01: tipo=uso_especifico, ambientes=Cozinha, potencia=2200 VA.

### Corrente por Circuito

- CIR-ILU-01: potencia=260 VA, tensao=127 V, corrente=2.047244094488188976377952756 A, origem_tensao=projeto.
- CIR-TUG-01: potencia=2200 VA, tensao=127 V, corrente=17.32283464566929133858267717 A, origem_tensao=projeto.
- CIR-ESP-01: potencia=2200 VA, tensao=220 V, corrente=10 A, origem_tensao=cargas_associadas.

### Condutores

#### Criterios de Instalacao

- CIR-ILU-01: material=cobre, isolacao=pvc, metodo=eletroduto_embutido, condutores_carregados=dois, tipo_instalacao=interna, temperatura=30 C.
- CIR-TUG-01: material=cobre, isolacao=pvc, metodo=eletroduto_embutido, condutores_carregados=dois, tipo_instalacao=interna, temperatura=30 C.
- CIR-ESP-01: material=cobre, isolacao=pvc, metodo=eletroduto_embutido, condutores_carregados=dois, tipo_instalacao=interna, temperatura=30 C.

#### Status do Dimensionamento

- CIR-ILU-01: bloqueado; motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..
- CIR-TUG-01: bloqueado; motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..
- CIR-ESP-01: bloqueado; motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..

### Hipoteses e Limitacoes

#### Hipoteses

- O MVP calcula apenas previsao minima de carga residencial por ambiente.
- Posicionamento fisico de tomadas nao e modelado nesta fase.
- Restricoes de zonas de banheiro, bancadas e uniformidade de distribuicao devem ser verificadas pelo projetista fora do algoritmo desta fase.
- Varandas sempre recebem uma tomada minima no MVP; excecoes construtivas nao sao modeladas.
- Ambientes classificados como OUTRO ou GARAGEM usam regra geral por area e perimetro.
- Cozinha, copa, copa-cozinha, area de servico e lavanderia formam um grupo funcional de politica; isso nao os classifica genericamente como molhados.
- OUTRO permanece uma categoria de compatibilidade e exige revisao manual do projetista para confirmar que a regra geral e adequada.
- Cargas de uso especifico sao declaradas pelo projetista em VA no MVP.
- O MVP nao converte W para VA automaticamente, pois isso exigiria fator de potencia explicitamente informado e validado.
- A divisao de circuitos da Fase 4 usa agrupamento logico inicial: iluminacao separada de TUG e cada carga especifica declarada em circuito proprio.
- A corrente da Fase 5 e calculada como corrente aparente a partir de VA e tensao nominal em V.
- A tensao do circuito e escolhida por prioridade: tensao direta do circuito, tensao declarada nas cargas associadas e tensao padrao do projeto.
- A Fase 6 apenas coleta criterios de instalacao para condutores; capacidade de conducao, fatores de correcao e secao minima permanecem pendentes.
- A Fase 7 implementa mecanismo de selecao preliminar, mas a politica padrao permanece bloqueada ate receber dados oficiais/licenciados parametrizados.
- A Fase 8 estrutura a parametrizacao de condutores, mas nao inclui valores de tabelas normativas oficiais.
- A Fase 8.5 exige metadados, criterios suportados e fonte rastreavel para qualquer conjunto parametrizado de condutores.
- A fonte normativa adotada como referencia tecnica do MVP e a ABNT NBR 5410:2004 Versao Corrigida:2008.

#### Limitacoes do MVP

- A NBR 5410 completa nao esta implementada.
- A Fase 7 nao seleciona condutores em modo profissional sem tabela oficial parametrizada; nao seleciona disjuntores e nao calcula queda de tensao.
- Cargas especificas sao apenas somadas como potencia aparente declarada.
- Demandas, simultaneidade e criterios de circuito dedicado permanecem fora do escopo desta fase.
- A quantidade de circuitos de iluminacao e TUG nao e otimizada por corrente ou queda de tensao nesta fase.
- Corrente calculada nao implica escolha automatica de protecao, condutor, DR, DPS ou eletroduto.
- Material, isolacao, metodo de instalacao, numero de condutores carregados, temperatura e agrupamento sao armazenados sem aplicar tabelas normativas.
- Selecoes demonstrativas exigem politica marcada como nao profissional e habilitacao explicita no algoritmo.
- A Fase 8 nao declara conformidade profissional de dimensionamento de condutores sem dados oficiais/licenciados completos e rastreaveis.
- A Fase 8.5 nao carrega dados reais da NBR 5410 no codigo produtivo e nao habilita uso profissional com dados demonstrativos.
- O registro da fonte normativa nao autoriza copia de tabelas completas, versionamento do PDF da norma ou declaracao de conformidade integral.

### Referencias Internas

- ECOP-SPECIFIC-LOAD-TOTAL: Agregacao de potencia aparente de cargas especificas declaradas (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-LOAD-FORECAST-AGGREGATION: Agregacao das parcelas da previsao de carga do ambiente (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-PROJECT-LOAD-FORECAST-AGGREGATION: Agregacao das previsoes de carga dos ambientes do projeto (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING: Agrupamento logico inicial de circuitos residenciais (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CIRCUIT-APPARENT-CURRENT: Calculo deterministico de corrente aparente por circuito (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-SIZING-PREPARATION: Preparacao de criterios de instalacao para dimensionamento futuro (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PRELIMINARY-SIZING: Selecao preliminar parametrizada de secao de condutor (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE: Governanca de parametrizacao oficial para condutores (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).
- ECOP-NORMATIVE-SOURCE-REGISTRATION: Registro da fonte normativa de referencia do MVP (EletroCopilot; EletroCopilot NBR5410 residencial MVP v0.9).

### Calculation Ledger

#### Previsao de carga - Casa Relatorios

- Passo: Potencia total prevista do projeto.
  - Formula: `P_projeto = soma(P_ambiente_i)`.
  - Resultado: 4660 VA.
  - Regras/referencias: ECOP-PROJECT-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A previsao de carga do projeto soma as previsoes de cada ambiente; nao ha divisao de circuitos nesta fase.

#### Previsao de carga - Sala

- Passo: Potencia minima de iluminacao.
  - Formula: `n_blocos = floor(max(A - A_base, 0) / A_bloco); P_iluminacao = P_base + n_blocos * P_adicional`.
  - Resultado: 160 VA.
  - Regras/referencias: NBR5410-9.5.2.1.2.
  - Justificativa: A potencia minima de iluminacao foi calculada a partir da area do ambiente e dos parametros normativos configurados.
- Passo: Quantidade minima de TUG.
  - Formula: `Q_tug = ceil(perimetro / passo_geral)`.
  - Resultado: 3 pontos.
  - Regras/referencias: NBR5410-9.5.2.2.1.
  - Justificativa: A quantidade minima de TUG foi calculada pelo criterio perimetro_geral, selecionado pela classificacao funcional do ambiente.
- Passo: Potencia minima de TUG.
  - Formula: `P_tug = Q_tug * P_padrao`.
  - Resultado: 300 VA.
  - Regras/referencias: NBR5410-9.5.2.2.2.
  - Justificativa: A potencia minima de TUG foi calculada a partir da quantidade minima de pontos e da classificacao do ambiente.
- Passo: Potencia minima total do ambiente.
  - Formula: `P_total = P_iluminacao + P_tug`.
  - Resultado: 460 VA.
  - Regras/referencias: ECOP-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A potencia total minima do ambiente soma as parcelas de iluminacao, tomadas de uso geral e cargas especificas declaradas quando existirem.

#### Previsao de carga - Cozinha

- Passo: Potencia minima de iluminacao.
  - Formula: `n_blocos = floor(max(A - A_base, 0) / A_bloco); P_iluminacao = P_base + n_blocos * P_adicional`.
  - Resultado: 100 VA.
  - Regras/referencias: NBR5410-9.5.2.1.2.
  - Justificativa: A potencia minima de iluminacao foi calculada a partir da area do ambiente e dos parametros normativos configurados.
- Passo: Quantidade minima de TUG.
  - Formula: `Q_tug = ceil(perimetro / passo_cozinha_servico)`.
  - Resultado: 4 pontos.
  - Regras/referencias: NBR5410-9.5.2.2.1.
  - Justificativa: A quantidade minima de TUG foi calculada pelo criterio perimetro_cozinha_servico, selecionado pela classificacao funcional do ambiente.
- Passo: Potencia minima de TUG.
  - Formula: `P_tug = Q_maior * P_maior + Q_padrao * P_padrao; Q_maior = min(Q_tug, limite_maior)`.
  - Resultado: 1900 VA.
  - Regras/referencias: NBR5410-9.5.2.2.2.
  - Justificativa: A potencia minima de TUG foi calculada a partir da quantidade minima de pontos e da classificacao do ambiente.
- Passo: Potencia total da carga especifica - Forno eletrico.
  - Formula: `P_carga_total = P_unitaria * quantidade`.
  - Resultado: 2200 VA.
  - Regras/referencias: ECOP-SPECIFIC-LOAD-TOTAL.
  - Justificativa: A carga especifica foi tratada como dado declarado pelo projetista; nao houve conversao automatica de W para VA.
- Passo: Potencia total de cargas especificas.
  - Formula: `P_especificas = soma(P_carga_total_i)`.
  - Resultado: 2200 VA.
  - Regras/referencias: ECOP-SPECIFIC-LOAD-TOTAL.
  - Justificativa: A potencia total de cargas especificas soma as potencias totais de cada carga TUE ou equipamento especifico informado.
- Passo: Potencia minima total do ambiente.
  - Formula: `P_total = P_iluminacao + P_tug + P_especificas`.
  - Resultado: 4200 VA.
  - Regras/referencias: ECOP-LOAD-FORECAST-AGGREGATION.
  - Justificativa: A potencia total minima do ambiente soma as parcelas de iluminacao, tomadas de uso geral e cargas especificas declaradas quando existirem.

#### Divisao logica de circuitos - Casa Relatorios

- Passo: Circuito sugerido CIR-ILU-01.
  - Formula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito logico de iluminacao separado dos circuitos de tomadas. Nesta fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou protecao.
- Passo: Circuito sugerido CIR-TUG-01.
  - Formula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2200 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito logico de tomadas de uso geral separado de iluminacao e cargas especificas. Nesta fase, as TUGs previstas sao agrupadas em um circuito inicial sem verificacao de corrente ou queda de tensao.
- Passo: Circuito sugerido CIR-ESP-01.
  - Formula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2200 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito logico proprio para carga de uso especifico ou equipamento especifico declarado. A Fase 4 nao verifica corrente, cabo, protecao ou queda de tensao.
- Passo: Resumo da divisao logica de circuitos.
  - Formula: `P_circuitos_total = soma(P_circuito_i)`.
  - Resultado: 4660 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Resumo da organizacao logica dos circuitos sugeridos. Esta etapa nao dimensiona condutores, dispositivos de protecao ou queda de tensao.

#### Circuito sugerido - CIR-ILU-01

- Passo: Circuito sugerido CIR-ILU-01.
  - Formula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 260 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito logico de iluminacao separado dos circuitos de tomadas. Nesta fase, todos os ambientes ficam agrupados em um circuito inicial sem dimensionamento de corrente, cabo ou protecao.

#### Circuito sugerido - CIR-TUG-01

- Passo: Circuito sugerido CIR-TUG-01.
  - Formula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2200 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito logico de tomadas de uso geral separado de iluminacao e cargas especificas. Nesta fase, as TUGs previstas sao agrupadas em um circuito inicial sem verificacao de corrente ou queda de tensao.

#### Circuito sugerido - CIR-ESP-01

- Passo: Circuito sugerido CIR-ESP-01.
  - Formula: `P_circuito = soma(P_carga_i)`.
  - Resultado: 2200 VA.
  - Regras/referencias: ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING.
  - Justificativa: Circuito logico proprio para carga de uso especifico ou equipamento especifico declarado. A Fase 4 nao verifica corrente, cabo, protecao ou queda de tensao.

#### Correntes aparentes dos circuitos - Casa Relatorios

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Formula: `I = S / U`.
  - Resultado: 2.047244094488188976377952756 A.
  - Regras/referencias: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potencia total do circuito e da tensao nominal disponivel. Esta etapa nao seleciona protecoes ou condutores.
- Passo: Corrente aparente do circuito CIR-TUG-01.
  - Formula: `I = S / U`.
  - Resultado: 17.32283464566929133858267717 A.
  - Regras/referencias: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potencia total do circuito e da tensao nominal disponivel. Esta etapa nao seleciona protecoes ou condutores.
- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Formula: `I = S / U`.
  - Resultado: 10 A.
  - Regras/referencias: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potencia total do circuito e da tensao nominal disponivel. Esta etapa nao seleciona protecoes ou condutores.

#### Corrente aparente - CIR-ILU-01

- Passo: Corrente aparente do circuito CIR-ILU-01.
  - Formula: `I = S / U`.
  - Resultado: 2.047244094488188976377952756 A.
  - Regras/referencias: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potencia total do circuito e da tensao nominal disponivel. Esta etapa nao seleciona protecoes ou condutores.

#### Corrente aparente - CIR-TUG-01

- Passo: Corrente aparente do circuito CIR-TUG-01.
  - Formula: `I = S / U`.
  - Resultado: 17.32283464566929133858267717 A.
  - Regras/referencias: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potencia total do circuito e da tensao nominal disponivel. Esta etapa nao seleciona protecoes ou condutores.

#### Corrente aparente - CIR-ESP-01

- Passo: Corrente aparente do circuito CIR-ESP-01.
  - Formula: `I = S / U`.
  - Resultado: 10 A.
  - Regras/referencias: ECOP-CIRCUIT-APPARENT-CURRENT.
  - Justificativa: A corrente aparente foi calculada a partir da potencia total do circuito e da tensao nominal disponivel. Esta etapa nao seleciona protecoes ou condutores.

#### Preparacao para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ILU-01.
  - Formula: `sem selecao de secao nesta fase`.
  - Resultado: nao calculada nesta fase mm2.
  - Regras/referencias: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-TUG-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-TUG-01.
  - Formula: `sem selecao de secao nesta fase`.
  - Resultado: nao calculada nesta fase mm2.
  - Regras/referencias: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ESP-01.
  - Formula: `sem selecao de secao nesta fase`.
  - Resultado: nao calculada nesta fase mm2.
  - Regras/referencias: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-ILU-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ILU-01.
  - Formula: `sem selecao de secao nesta fase`.
  - Resultado: nao calculada nesta fase mm2.
  - Regras/referencias: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-TUG-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-TUG-01.
  - Formula: `sem selecao de secao nesta fase`.
  - Resultado: nao calculada nesta fase mm2.
  - Regras/referencias: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

#### Preparacao para dimensionamento de condutor - CIR-ESP-01

- Passo: Preparacao dos dados de instalacao para o circuito CIR-ESP-01.
  - Formula: `sem selecao de secao nesta fase`.
  - Resultado: nao calculada nesta fase mm2.
  - Regras/referencias: ECOP-CONDUCTOR-SIZING-PREPARATION.
  - Justificativa: Os criterios de instalacao foram associados ao circuito para permitir dimensionamento futuro. Nenhuma bitola foi selecionada.

## Lista de Materiais Inicial

### Avisos

- Lista preliminar baseada apenas nos resultados deterministicos ja calculados com seguranca. Nao substitui levantamento final, lista de compra definitiva ou validacao profissional.
- Esta lista nao representa lista de compra definitiva.
- Cabos, protecoes e eletrodutos dependem de fases futuras.
- A NBR 5410 completa nao esta implementada.
- PDF, IA, banco e interface nao sao usados nesta renderizacao.

### Projeto

- Nome: Casa Relatorios.
- Tipo: residencial.

### Itens Preliminares

- Ponto logico preliminar de iluminacao - Sala: tipo=ponto_iluminacao; quantidade=1 ponto logico; origem=previsao_minima_iluminacao; ambiente=Sala; observacao=Representa ambiente com previsao minima de iluminacao; nao define quantidade final de luminarias ou comandos..
- Ponto logico preliminar de iluminacao - Cozinha: tipo=ponto_iluminacao; quantidade=1 ponto logico; origem=previsao_minima_iluminacao; ambiente=Cozinha; observacao=Representa ambiente com previsao minima de iluminacao; nao define quantidade final de luminarias ou comandos..
- Pontos minimos de TUG - Sala: tipo=ponto_tug; quantidade=3 ponto; origem=previsao_minima_tug; ambiente=Sala; observacao=Quantidade minima prevista; posicionamento fisico e especificacao final dos mecanismos permanecem pendentes..
- Pontos minimos de TUG - Cozinha: tipo=ponto_tug; quantidade=4 ponto; origem=previsao_minima_tug; ambiente=Cozinha; observacao=Quantidade minima prevista; posicionamento fisico e especificacao final dos mecanismos permanecem pendentes..
- Carga especifica/TUE - Forno eletrico: tipo=carga_especifica; quantidade=1 unidade; origem=carga_declarada; ambiente=Cozinha; observacao=Potencia aparente total declarada: 2200 VA..
- Circuito sugerido CIR-ILU-01 (iluminacao): tipo=circuito_sugerido; quantidade=1 circuito sugerido; origem=divisao_logica_circuitos; circuito=CIR-ILU-01; observacao=Potencia total: 260 VA; corrente aparente: 2.047244094488188976377952756 A. Nao define disjuntor, cabo ou eletroduto..
- Circuito sugerido CIR-TUG-01 (tomadas_uso_geral): tipo=circuito_sugerido; quantidade=1 circuito sugerido; origem=divisao_logica_circuitos; circuito=CIR-TUG-01; observacao=Potencia total: 2200 VA; corrente aparente: 17.32283464566929133858267717 A. Nao define disjuntor, cabo ou eletroduto..
- Circuito sugerido CIR-ESP-01 (uso_especifico): tipo=circuito_sugerido; quantidade=1 circuito sugerido; origem=divisao_logica_circuitos; circuito=CIR-ESP-01; observacao=Potencia total: 2200 VA; corrente aparente: 10 A. Nao define disjuntor, cabo ou eletroduto..

### Observacoes sobre Condutores

- CIR-ILU-01: motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..
- CIR-TUG-01: motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..
- CIR-ESP-01: motivo=ausencia_dados_oficiais_licenciados; mensagem=politica de dimensionamento preliminar nao possui tabela de capacidade parametrizada..

### Itens Pendentes

Itens abaixo nao foram incluidos como materiais finais.

- Cabos com bitola final: dependem de dimensionamento final de condutores.
- Disjuntores definitivos: dependem de fase futura de protecao.
- DR e DPS: dependem de criterios ainda nao implementados.
- Eletrodutos: dependem de roteamento, ocupacao e criterios futuros.
- Quadro de distribuicao dimensionado: depende de circuitos, protecoes e reserva tecnica futuros.
- Dispositivos de protecao complementares: dependem de fases futuras de coordenacao e seguranca.

### Limitacoes

- A NBR 5410 completa nao esta implementada.
- Cabos com bitola final dependem de dimensionamento futuro de condutores.
- Disjuntores e dispositivos de protecao dependem de fase futura especifica.
- DR, DPS e eletrodutos nao sao dimensionados nesta fase.
- Quadro de distribuicao nao e dimensionado nesta fase.
- A lista nao gera PDF, nao usa IA, nao acessa banco e nao acessa interface.
