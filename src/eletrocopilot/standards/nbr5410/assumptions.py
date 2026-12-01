"""Assumptions adopted by the residential MVP policies."""

ASSUMPTIONS: tuple[str, ...] = (
    "O MVP calcula previsão de carga residencial com pontos TUG "
    "declarados ou mínimos estimados.",
    "O posicionamento físico de tomadas não é modelado nesta fase; a equipe de "
    "projeto deve verificar as duas tomadas de corrente sobre a bancada da pia.",
    "Restrições de zonas de banheiro, bancadas e uniformidade de distribuição "
    "devem ser verificadas pelo projetista fora do algoritmo desta fase.",
    "Varandas sempre recebem uma tomada mínima no MVP; exceções construtivas "
    "não são modeladas.",
    "Ambientes classificados como OUTRO ou GARAGEM usam regra geral por área "
    "e perímetro.",
    "Cozinha, copa, copa-cozinha, área de serviço e lavanderia formam um grupo "
    "funcional de política; isso não os classifica genericamente como molhados.",
    "A categoria cozinha-área de serviço é explícita. O uso de 'Análogo ao "
    "grupo cozinha/serviço' depende de classificação manual do projetista e adota "
    "o grupo funcional de cozinha e serviço.",
    "OUTRO permanece uma categoria de compatibilidade e exige revisão manual "
    "do projetista para confirmar que a regra geral é adequada.",
    "O total de pontos TUG previsto inclui os mínimos e representa pontos físicos, "
    "não módulos nem unidades de carga. Sem declaração, a origem permanece estimada.",
    "A política interna aplica automaticamente a alternativa de potência acima "
    "de seis pontos abrangidos; não oferece seleção entre os critérios nesta fase.",
    "Ambientes análogos exigem justificativa manual rastreável. Total de pontos "
    "explícito e cargas TUG legadas no mesmo ambiente exigem reconciliação manual.",
    "Cargas de uso específico são declaradas pelo projetista em VA no MVP.",
    "O MVP não converte W para VA automaticamente, pois isso exigiria fator "
    "de potência explicitamente informado e validado.",
    "A divisão de circuitos da Fase 4 usa agrupamento lógico inicial: "
    "iluminação separada de TUG e cada carga específica declarada em circuito "
    "próprio.",
    "A corrente da Fase 5 é calculada como corrente aparente a partir de VA e "
    "tensão nominal em V.",
    "A tensão do circuito é escolhida por prioridade: tensão direta do "
    "circuito, tensão declarada nas cargas associadas e tensão padrão do "
    "projeto.",
    "A Fase 6 apenas coleta critérios de instalação para condutores; capacidade "
    "de condução, fatores de correção e seção mínima permanecem pendentes.",
    "A Fase 7 implementa mecanismo de seleção preliminar, mas a política padrão "
    "permanece bloqueada até receber dados oficiais/licenciados parametrizados.",
    "A Fase 8 estrutura a parametrização de condutores, mas não inclui valores "
    "de tabelas normativas oficiais.",
    "A Fase 8.5 exige metadados, critérios suportados e fonte rastreável para "
    "qualquer conjunto parametrizado de condutores.",
    "A fonte normativa adotada como referência técnica do MVP é a ABNT NBR "
    "5410:2004 Versão Corrigida:2008.",
)

MVP_LIMITATIONS: tuple[str, ...] = (
    "A NBR 5410 completa não está implementada.",
    "A Fase 7 não seleciona condutores em modo profissional sem tabela oficial "
    "parametrizada; não seleciona disjuntores e não calcula queda de tensão.",
    "Cargas específicas são apenas somadas como potência aparente declarada.",
    "Demandas, simultaneidade e critérios de circuito dedicado permanecem fora "
    "do escopo desta fase.",
    "A quantidade de circuitos de iluminação e TUG não é otimizada por corrente "
    "ou queda de tensão nesta fase.",
    "A previsão mínima de TUG ainda não modela as duas tomadas de corrente "
    "sobre a bancada da pia; a alternativa de potência acima de seis pontos é "
    "aplicada na previsão do projeto, mas não no cálculo isolado de ambiente.",
    "Corrente calculada não implica escolha automática de proteção, condutor, "
    "DR, DPS ou eletroduto.",
    "Material, isolação, método de instalação, número de condutores carregados, "
    "temperatura e agrupamento são armazenados sem aplicar tabelas normativas.",
    "Seleções demonstrativas exigem política marcada como não profissional e "
    "habilitação explícita no algoritmo.",
    "A Fase 8 não declara conformidade profissional de dimensionamento de "
    "condutores sem dados oficiais/licenciados completos e rastreáveis.",
    "A Fase 8.5 não carrega dados reais da NBR 5410 no código produtivo e não "
    "habilita uso profissional com dados demonstrativos.",
    "O registro da fonte normativa não autoriza cópia de tabelas completas, "
    "versionamento do PDF da norma ou declaração de conformidade integral.",
)
