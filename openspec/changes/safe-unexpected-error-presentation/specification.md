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
