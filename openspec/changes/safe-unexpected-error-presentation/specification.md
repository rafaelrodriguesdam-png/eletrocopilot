# Specification

## Current Behavior

Falhas inesperadas em pelo menos uma acao da interface podiam exibir detalhes
tecnicos derivados da excecao. Esse comportamento podia revelar tipo da excecao,
mensagem interna, caminho local, traceback ou dados fornecidos pelo usuario.

## Expected Behavior

A interface deve capturar excecoes inesperadas somente nas fronteiras de acoes
do usuario e exibir mensagens seguras. A mensagem visivel nao deve conter:

- `str(exc)`;
- `repr(exc)`;
- `type(exc).__name__`;
- traceback;
- caminho local;
- nome interno de arquivo ou chave;
- conteudo importado;
- valores fornecidos pelo usuario;
- segredos, senhas ou tokens.

O log interno tambem nao deve conter esses dados. Ele deve registrar somente
mensagem fixa, operation ID e `details_suppressed=true`, sem `logger.exception`,
sem `exc_info`, sem traceback e sem qualquer parte do objeto da excecao.

## Acceptance Criteria

- [ ] Falha inesperada em geracao mostra mensagem segura e preserva dados.
- [ ] Falha inesperada em importacao JSON preserva projeto atual.
- [ ] Falha inesperada em exportacao JSON nao cria download.
- [ ] Falha inesperada em CSV nao cria downloads parciais.
- [ ] Falha inesperada em memorial Markdown mostra mensagem segura.
- [ ] Falha inesperada em materiais Markdown mostra mensagem segura.
- [ ] Falha inesperada em relatorio consolidado Markdown mostra mensagem segura.
- [ ] Validacoes esperadas continuam especificas.
- [ ] A camada de apresentacao nao usa `st.exception`.
- [ ] Nenhum teste encontra token, caminho, tipo de excecao ou mensagem sentinela
  na UI.
- [ ] O log formatado completo contem `details_suppressed=true`.
- [ ] O log formatado completo nao contem token, caminho, tipo de excecao,
  traceback ou mensagem original.

## Errors

Mensagens esperadas de validacao continuam especificas para entradas invalidas.
Mensagens inesperadas devem ser genericas o suficiente para nao vazar dados, mas
claras o suficiente para orientar tentativa posterior e preservacao de estado.

## Non-Functional Requirements

A solucao nao deve adicionar dependencia. O log deve usar `logging` padrao,
mensagem fixa, identificador de operacao e marcador de detalhes suprimidos. A
interface nao deve usar `except BaseException`, nem um handler global que
interfira no ciclo do Streamlit.

APPSEC-004 so deve ser declarado totalmente mitigado depois de validacao remota
da beta.

## Remote Validation Evidence

Em 15/07/2026, a politica foi validada em uma aplicacao publica temporaria e
isolada no Streamlit Community Cloud, usando a operacao `generate_results` e uma
excecao sentinela ficticia com `SECRET_TOKEN=abc123`, caminho Windows
`C:\Users\Rafael\projeto.json`, caminho Linux `/home/app/private/project.json`,
`conteudo_confidencial` e tipo `RuntimeError`.

A interface exibiu somente a mensagem segura de erro inesperado e nao exibiu
tipo da excecao, mensagem original, traceback, token ficticio, caminhos internos
ou conteudo confidencial ficticio. Os logs remotos registraram somente
`operation=generate_results` e `details_suppressed=true`, sem os dados
sentinela.

Apos o teste, a aplicacao temporaria do Streamlit, o repositorio publico
temporario e a pasta local temporaria foram excluidos. O repositorio oficial e a
beta oficial permaneceram intactos.

APPSEC-004 foi totalmente mitigado para as fronteiras de apresentacao protegidas
e para a politica central de logging validada. Esta conclusao nao afirma que o
sistema inteiro esta livre de qualquer falha de seguranca.
