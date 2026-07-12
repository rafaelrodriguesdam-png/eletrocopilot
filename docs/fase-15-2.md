# Fase 15.2 - QA pesado do JSON

## Objetivo

A Fase 15.2 reforca a confiabilidade da exportacao e importacao JSON local da
interface Streamlit. A fase nao adiciona funcionalidade nova: ela amplia testes,
documentacao e cobertura de casos adversos em cima do contrato criado nas fases
15 e 15.1.

O foco foi tratar o arquivo JSON como entrada externa nao confiavel, garantindo
que erros sejam rejeitados com mensagens amigaveis e sem atualizar parcialmente
o `session_state`.

## Categorias testadas

- arquivo vazio;
- JSON malformado;
- conteudo em UTF-8 invalido;
- raiz com tipo errado, como array, string ou `null`;
- `schema_version` ausente, desconhecido ou com tipo errado;
- campos extras no nivel raiz, em projeto, ambiente, carga e criterios de
  condutor;
- ambientes com tipo estrutural errado;
- ambiente sem nome ou com valores fisicos invalidos;
- cargas com tipo estrutural errado;
- carga sem nome, potencia invalida, quantidade invalida ou tensao invalida;
- criterios de condutor ausentes, com tipo estrutural errado ou valor
  desconhecido;
- caracteres especiais e nomes longos dentro do contrato atual;
- importacao valida depois de uma falha;
- round-trip exportar, importar e executar o fluxo existente.

## Importacao tudo-ou-nada

A interface so aplica o projeto importado depois que o arquivo passa por todas
as etapas:

1. leitura do conteudo bruto;
2. decodificacao UTF-8;
3. parse JSON;
4. validacao Pydantic do contrato externo;
5. conversao para os modelos internos da interface;
6. validacao interna do fluxo Streamlit.

Se qualquer etapa falhar, o erro e convertido para `StreamlitInputValidationError`
e a interface mostra uma mensagem amigavel. O estado atual nao e substituido.

## Protecao do session_state

Os testes confirmam que JSON invalido nao altera nome do projeto nem ambientes
ja carregados. Tambem foi testado que uma importacao valida depois de uma falha
continua funcionando normalmente.

Essa protecao e importante porque o `session_state` e temporario e por usuario:
ele guarda os dados da tela, mas nao deve receber informacao parcial de arquivo
externo.

## Limites mantidos

O JSON local continua salvando apenas dados de entrada. Ele nao salva resultados
calculados, memorial renderizado, lista de materiais, relatorio consolidado,
PDF, norma, tabela normativa, cache, senha, token ou dado sensivel.

Pydantic continua restrito a borda do JSON em `presentation/streamlit`. Ele nao
entra no dominio, nao substitui DTOs internos, nao executa calculos e nao altera
o motor deterministico.

## Fora do escopo

Nao foram implementados CSV, Excel, graficos, PDF, IA, banco de dados, login,
deploy, Docker, FastAPI, disjuntores, queda de tensao, DR, DPS, eletrodutos,
planta eletrica, diagrama unifilar, selecao final de cabos ou novas regras
normativas.
