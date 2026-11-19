# EletroCopilot

Documentação técnica e acadêmica do EletroCopilot.

O EletroCopilot é um MVP acadêmico para apoiar a organização de projetos
elétricos residenciais. Ele atua como copiloto técnico e não substitui validação
profissional.

## Estado atual

O projeto já possui:

- interface Streamlit com execução local e beta pública publicada;
- dados de demonstração residencial;
- edição e remoção de ambientes e cargas específicas;
- exportação e importação local de dados de entrada em JSON com limites operacionais de beta;
- exportação CSV simples dos resultados tabulares;
- previsão de iluminação;
- previsão de TUG;
- cargas específicas/TUE;
- divisão lógica inicial de circuitos;
- corrente por circuito;
- estimativa acadêmica de queda de tensão por trecho, com entradas explícitas
  e memória separada na página Circuitos e fases;
- memorial descritivo e de cálculo preliminar;
- levantamento preliminar de pontos, cargas e circuitos;
- relatório preliminar do projeto elétrico em Markdown;
- protecao de textos fornecidos pelo usuario nos relatorios Markdown;
- apresentacao segura de erros inesperados na interface Streamlit;
- identificacao visual de beta para testadores;
- documentação de operação e validação da beta remota pública;
- governanca para desenvolvimento assistido por IA;
- documentação para apresentação acadêmica local.

## Limitações atuais

O MVP ainda não implementa:

- PDF;
- IA;
- banco de dados;
- login;
- disjuntores;
- queda acumulada da instalação e cálculo trifásico de queda;
- DR, DPS ou eletrodutos;
- seleção final de cabos.

## Comece por aqui

- Para ver a versao congelada: `MVP Local Academico v0.1`.
- Para preparar backup privado: `GitHub Privado`.
- Para revisar antes do primeiro push: `Pre-Push para GitHub Privado`.
- Para revisar apos o primeiro push: `Pos-Push para GitHub Privado`.
- Para orientar colaboradores: `Colaboracao Privada`.
- Para decidir quem convidar: `Governanca de Colaboradores`.
- Para usar issues e PRs: `Templates GitHub`.
- Para proteger a main e revisar PRs: `Protecao da Main e PR`.
- Para priorizar ideias futuras: `Backlog e Priorizacao`.
- Para orientar agentes de IA: `Governanca de Agentes`.
- Para revisar antes de commit assistido por IA: `Portao de Aprovacao IA`.
- Para operar ou validar a beta remota pública: `Beta Remota`.
- Para orientar testadores beta: `Roteiro para Testadores Beta`.
- Para registrar feedback beta: `Modelo de Feedback Beta`.
- Para revisar dependencias e operacao da beta: `Fase 22C.1`.
- Para acompanhar a correcao controlada do Black: `Fase 22C.2a.1`.
- Para acompanhar a correcao controlada do Pytest: `Fase 22C.2a.2`.
- Para consultar a politica de seguranca documental: `Fase 22C.2b`.
- Para acompanhar o requisito minimo do Streamlit: `Fase 22C.2c`.
- Para consultar o endurecimento das fronteiras numericas: `Fase 23C`.
- Para consultar o limite operacional de quantidade: `Fase 23C.1`.
- Para consultar a política de precisão, unidades e arredondamento: `Fase 23D`.
- Para consultar o piloto de testes baseados em propriedades: `Fase 23E`.
- Para consultar o contrato de versionamento e reprodutibilidade: `Fase 23F`.
- Para consultar os casos de referência independentes: `Fase 23G`.
- Para consultar manifestos e fingerprints reproduzíveis: `Fase 23H`.
- Para publicar manualmente no futuro: `Checklist Deploy Streamlit`.
- Para salvar/carregar dados locais: `JSON Local`.
- Para entender decisoes arquiteturais: `ADRs`.
- Para entender a estrutura dos documentos Markdown: `Estrutura dos Relatorios Markdown`.
- Para executar: `Como Rodar Localmente`.
- Para apresentar: `Apresentação Acadêmica Local`.
- Para explicar ao grupo: `Resumo para o Grupo`.
- Para consultar o estado oficial atual: `Baseline do MVP pós-Fase 23J`.
- Para consultar fontes e cobertura: `Matriz normativa e de cobertura`.
- Para consultar o caso Pedro/Rafael: `REF-HOUSE-PEDRO-RAFAEL-001`.
- Para entender a evolução: `Roadmap`.
