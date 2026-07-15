# Fase 22B.4 - Apresentacao segura de erros inesperados

## Objetivo

Mitigar exclusivamente o APPSEC-004, identificado na auditoria AppSec como
exposicao potencial de detalhes tecnicos de excecoes na interface Streamlit.

A fase impede que falhas inesperadas em acoes da interface exibam:

- tipo da excecao;
- mensagem interna original;
- traceback;
- caminhos locais;
- nomes internos de arquivos ou chaves;
- conteudo importado;
- valores fornecidos pelo usuario;
- tokens, senhas ou outros segredos.

## Decisao tecnica

Foi criada uma politica central em
`src/eletrocopilot/presentation/error_handling.py`.

Essa politica define:

- identificadores estaveis de operacao;
- mensagens seguras em portugues;
- funcao de log interno com `logging` padrao;
- separacao entre erros esperados de validacao e erros inesperados.

A interface Streamlit chama essa politica apenas nas fronteiras de acao do
usuario. O dominio, o motor de engenharia, os calculos eletricos, JSON schema,
CSV e renderizadores de relatorio nao receberam novas regras de engenharia.

## Operacoes cobertas

Os identificadores estaveis desta fase sao:

- `generate_results`;
- `import_project_json`;
- `export_project_json`;
- `export_csv`;
- `export_markdown`;
- `render_memorial`;
- `render_materials`;
- `render_consolidated_report`.

## Fronteiras protegidas

Foram protegidas as seguintes acoes da interface:

- gerar resultados;
- importar JSON local;
- exportar JSON local;
- preparar exportacoes CSV;
- exibir memorial Markdown;
- exibir lista de materiais Markdown;
- exibir relatorio consolidado Markdown.

Quando ocorre erro inesperado, a interface mostra apenas uma mensagem segura.
O log interno registra somente mensagem fixa, identificador de operacao e o
marcador `details_suppressed=true`.

Nao sao registrados traceback, tipo da excecao, mensagem original, caminhos
locais, conteudo do usuario, conteudo JSON, tokens ou segredos. A funcao de log
continua recebendo o objeto da excecao para preservar a assinatura da interface,
mas nao usa nenhuma parte dele.

Durante a revisao humana, foi confirmado que `logger.exception` nao era seguro
para esta politica: mesmo com mensagem principal fixa, o log formatado inclui
`exc_info`, traceback, tipo da excecao e `str(exc)`. A implementacao foi ajustada
para `logger.error` sem `exc_info`.

## Validacoes esperadas preservadas

Erros esperados e controlados continuam especificos, por exemplo:

- JSON acima de 1 MiB;
- JSON malformado;
- formato invalido;
- limite de ambientes;
- limite de texto;
- potencia invalida;
- campos obrigatorios;
- tensao invalida.

Esses casos continuam usando `StreamlitInputValidationError` e mensagens de
validacao da camada de entrada. A nova politica e usada somente para falhas
inesperadas.

## Preservacao de estado

A fase preserva o estado atual em caso de falha inesperada:

- importacao JSON continua tudo-ou-nada;
- falha na importacao nao altera o projeto atual;
- falha na geracao nao substitui resultado ou assinatura anteriores;
- falha em exportacao JSON nao cria botao de download;
- falha em CSV prepara todos os payloads antes de renderizar botoes, evitando
  download parcial;
- falha em Markdown nao altera dados de entrada ou resultados.

## Testes adicionados

Foram adicionados testes com excecoes sentinela contendo token, caminhos locais,
tipo de excecao e mensagem interna. Os testes verificam que a UI nao contem:

- `SECRET_TOKEN`;
- `abc123`;
- `C:\Users`;
- `/home/app`;
- `RuntimeError`;
- `ValueError`;
- `KeyError`;
- `traceback`;
- `conteudo_confidencial`;
- mensagem original da excecao.

Tambem foi testado que:

- o log formatado completo contem `operation=generate_results` e
  `details_suppressed=true`;
- o log formatado completo nao contem traceback, tipo da excecao, mensagem
  original, caminhos ou tokens da excecao sentinela;
- validacoes esperadas continuam especificas;
- resultado anterior e assinatura sao preservados apos falha inesperada;
- importacao inesperada preserva o projeto atual;
- exportacao JSON inesperada nao cria download;
- CSV inesperado nao cria downloads parciais;
- memorial, materiais e relatorio usam mensagem segura;
- a camada de apresentacao nao usa `st.exception`.

## O que nao mudou

Esta fase nao alterou:

- motor de engenharia;
- dominio;
- DTOs;
- schema JSON;
- calculos eletricos;
- regras normativas;
- PDF;
- IA;
- banco de dados;
- login;
- deploy;
- disjuntores;
- queda de tensao;
- DR, DPS, eletrodutos ou cabos finais.

## Limitacoes

A protecao cobre as fronteiras Streamlit existentes. Novas acoes de usuario que
possam falhar inesperadamente devem usar a mesma politica central e receber
teste com excecao sentinela.

A fase nao implementa auditoria de dependencias, monitoramento remoto,
telemetria, rastreamento de incidentes ou correlacao distribuida de logs.

Implementacao e testes locais estao concluidos, mas APPSEC-004 ainda depende de
validacao remota da beta antes de ser considerado totalmente mitigado.
