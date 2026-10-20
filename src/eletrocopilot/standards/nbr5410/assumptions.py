"""Assumptions adopted by the residential MVP policies."""

ASSUMPTIONS: tuple[str, ...] = (
    "O MVP calcula previsao de carga residencial com pontos TUG "
    "declarados ou minimos estimados.",
    "O posicionamento fisico de tomadas nao e modelado nesta fase; a equipe de "
    "projeto deve verificar as duas tomadas de corrente sobre a bancada da pia.",
    "Restricoes de zonas de banheiro, bancadas e uniformidade de distribuicao "
    "devem ser verificadas pelo projetista fora do algoritmo desta fase.",
    "Varandas sempre recebem uma tomada minima no MVP; excecoes construtivas "
    "nao sao modeladas.",
    "Ambientes classificados como OUTRO ou GARAGEM usam regra geral por area "
    "e perimetro.",
    "Cozinha, copa, copa-cozinha, area de servico e lavanderia formam um grupo "
    "funcional de politica; isso nao os classifica genericamente como molhados.",
    "A categoria cozinha-área de serviço é explícita. O uso de 'Análogo ao "
    "grupo cozinha/serviço' depende de classificação manual do projetista e adota "
    "o grupo funcional de cozinha e serviço.",
    "OUTRO permanece uma categoria de compatibilidade e exige revisao manual "
    "do projetista para confirmar que a regra geral e adequada.",
    "O total de pontos TUG previsto inclui os minimos e representa pontos fisicos, "
    "nao modulos nem unidades de carga. Sem declaracao, a origem permanece estimada.",
    "A politica interna aplica automaticamente a alternativa de potencia acima "
    "de seis pontos abrangidos; nao oferece selecao entre os criterios nesta fase.",
    "Ambientes analogos exigem justificativa manual rastreavel. Total de pontos "
    "explicito e cargas TUG legadas no mesmo ambiente exigem reconciliacao manual.",
    "Cargas de uso especifico sao declaradas pelo projetista em VA no MVP.",
    "O MVP nao converte W para VA automaticamente, pois isso exigiria fator "
    "de potencia explicitamente informado e validado.",
    "A divisao de circuitos da Fase 4 usa agrupamento logico inicial: "
    "iluminacao separada de TUG e cada carga especifica declarada em circuito "
    "proprio.",
    "A corrente da Fase 5 e calculada como corrente aparente a partir de VA e "
    "tensao nominal em V.",
    "A tensao do circuito e escolhida por prioridade: tensao direta do "
    "circuito, tensao declarada nas cargas associadas e tensao padrao do "
    "projeto.",
    "A Fase 6 apenas coleta criterios de instalacao para condutores; capacidade "
    "de conducao, fatores de correcao e secao minima permanecem pendentes.",
    "A Fase 7 implementa mecanismo de selecao preliminar, mas a politica padrao "
    "permanece bloqueada ate receber dados oficiais/licenciados parametrizados.",
    "A Fase 8 estrutura a parametrizacao de condutores, mas nao inclui valores "
    "de tabelas normativas oficiais.",
    "A Fase 8.5 exige metadados, criterios suportados e fonte rastreavel para "
    "qualquer conjunto parametrizado de condutores.",
    "A fonte normativa adotada como referencia tecnica do MVP e a ABNT NBR "
    "5410:2004 Versao Corrigida:2008.",
)

MVP_LIMITATIONS: tuple[str, ...] = (
    "A NBR 5410 completa nao esta implementada.",
    "A Fase 7 nao seleciona condutores em modo profissional sem tabela oficial "
    "parametrizada; nao seleciona disjuntores e nao calcula queda de tensao.",
    "Cargas especificas sao apenas somadas como potencia aparente declarada.",
    "Demandas, simultaneidade e criterios de circuito dedicado permanecem fora "
    "do escopo desta fase.",
    "A quantidade de circuitos de iluminacao e TUG nao e otimizada por corrente "
    "ou queda de tensao nesta fase.",
    "A previsão mínima de TUG ainda não modela as duas tomadas de corrente "
    "sobre a bancada da pia; a alternativa de potência acima de seis pontos é "
    "aplicada na previsão do projeto, mas não no cálculo isolado de ambiente.",
    "Corrente calculada nao implica escolha automatica de protecao, condutor, "
    "DR, DPS ou eletroduto.",
    "Material, isolacao, metodo de instalacao, numero de condutores carregados, "
    "temperatura e agrupamento sao armazenados sem aplicar tabelas normativas.",
    "Selecoes demonstrativas exigem politica marcada como nao profissional e "
    "habilitacao explicita no algoritmo.",
    "A Fase 8 nao declara conformidade profissional de dimensionamento de "
    "condutores sem dados oficiais/licenciados completos e rastreaveis.",
    "A Fase 8.5 nao carrega dados reais da NBR 5410 no codigo produtivo e nao "
    "habilita uso profissional com dados demonstrativos.",
    "O registro da fonte normativa nao autoriza copia de tabelas completas, "
    "versionamento do PDF da norma ou declaracao de conformidade integral.",
)
