# JSON local do projeto

O JSON local permite salvar e carregar os dados de entrada do MVP Streamlit do
EletroCopilot. Ele foi criado para uso local e academico, sem banco de dados.

## O que o arquivo salva

- nome do projeto;
- tensao padrao;
- ambientes;
- tipo, area e perimetro de cada ambiente;
- cargas especificas/TUE declaradas;
- nome, tipo, potencia, quantidade e tensao opcional da carga;
- criterios de condutores apenas para rastreabilidade.

## O que o arquivo nao salva

- resultados calculados;
- memorial renderizado;
- lista de materiais renderizada;
- relatorio consolidado renderizado;
- cache;
- estado interno desnecessario da sessao Streamlit;
- PDFs;
- norma NBR 5410;
- tabelas normativas;
- senhas, tokens, chaves ou dados sensiveis.

## Como exportar

1. Abra a interface local com `uv run streamlit run streamlit_app.py`.
2. Preencha um projeto valido ou clique em `Carregar exemplo residencial`.
3. Confira os ambientes e cargas cadastrados.
4. Use `Exportar projeto JSON`.
5. Guarde o arquivo como arquivo local do usuario.

## Como importar

1. Abra a interface local.
2. Em `Arquivo JSON local`, selecione o arquivo `.json`.
3. Clique em `Carregar JSON importado`.
4. Revise os dados importados antes de gerar resultados.
5. Gere os resultados usando o mesmo fluxo do MVP.

Antes de atualizar a tela, o arquivo passa por modelos Pydantic especificos do
contrato JSON. Esses modelos validam estrutura, tipos, campos obrigatorios,
campos desconhecidos e versao do schema. Somente depois da validacao o arquivo e
convertido para os objetos internos da interface.

## Versao do schema

A versao atual e `1.0`. Esse campo existe para permitir migracoes futuras. Se o
arquivo tiver uma versao desconhecida, a interface rejeita a importacao com
mensagem amigavel.

## Campos desconhecidos

Campos desconhecidos sao rejeitados por `ConfigDict(extra="forbid")`. A decisao
e conservadora: se um arquivo tem dados fora do contrato, o usuario precisa
revisar a origem antes de carregar no MVP.

## Importacao tudo-ou-nada

A importacao so atualiza o `session_state` depois que o JSON foi lido, validado
pelo Pydantic e convertido para o modelo interno da interface. Se o arquivo tiver
erro, a tela mostra mensagem amigavel e os dados ja carregados permanecem como
estavam.

## Papel do Pydantic

Pydantic atua apenas como porteiro do arquivo externo. Ele nao substitui DTOs
internos, nao entra no motor de engenharia e nao executa calculos. O motor
deterministico em Python continua sendo a unica fonte de calculos do sistema.

## Segurança e cuidados

O arquivo JSON deve ser tratado como arquivo do usuario. Ele nao deve conter
norma licenciada, PDF, senhas, tokens, chaves, informacoes pessoais sensiveis ou
dados de terceiros sem autorizacao.

JSON local nao substitui banco de dados, controle de versao, backup externo nem
validacao profissional do projeto eletrico.
