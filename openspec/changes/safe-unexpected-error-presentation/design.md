# Design

## Affected Files

- File: `src/eletrocopilot/presentation/error_handling.py`
- File: `src/eletrocopilot/presentation/streamlit/app.py`
- File: `tests/unit/presentation/test_streamlit_safe_unexpected_errors.py`
- File: `docs/fase-22b4.md`

## Architecture

A politica central fica em `presentation/error_handling.py`, fora do modulo
Streamlit, para manter as mensagens e operacoes reutilizaveis pela camada de
apresentacao.

`streamlit/app.py` continua responsavel por chamar `st.error`, mas recebe o
texto seguro da politica central. O modulo de politica nao importa Streamlit.

## Flow

1. A acao do usuario entra pela interface Streamlit.
2. A interface executa validacoes esperadas.
3. Erros `StreamlitInputValidationError` continuam exibindo mensagens
   especificas.
4. Uma excecao inesperada capturada na fronteira da acao chama a politica
   central.
5. O log interno recebe mensagem fixa, `operation_id` e
   `details_suppressed=true`.
6. A UI exibe apenas mensagem segura.
7. Nenhum estado de resultado e substituido se a operacao falhar antes do
   sucesso completo.

O log nao usa `logger.exception`, `exc_info=True`, traceback, tipo da excecao,
`str(exc)`, `repr(exc)` ou mensagem original. O objeto da excecao e recebido
pela funcao para manter a assinatura da camada de apresentacao, mas os detalhes
sao deliberadamente suprimidos.

## Operations

As operacoes estaveis sao:

- `generate_results`;
- `import_project_json`;
- `export_project_json`;
- `export_csv`;
- `export_markdown`;
- `render_memorial`;
- `render_materials`;
- `render_consolidated_report`.

## State Preservation

- JSON importado so e aplicado apos validacao e importacao bem-sucedidas.
- Resultado e assinatura so sao atualizados apos geracao completa.
- CSVs sao todos preparados antes de renderizar botoes de download.
- JSON de exportacao so renderiza botao apos payload e bytes prontos.
- Markdown renderizado com falha mostra mensagem segura e preserva dados.

## Alternatives Considered

- Alternative: handler global para toda a aplicacao Streamlit.
  - Rejeitada por risco de interferir no ciclo de execucao do Streamlit e
    mascarar erros fora das fronteiras de usuario.
- Alternative: mostrar expander tecnico para usuarios beta.
  - Rejeitada porque o detalhe tecnico pode conter caminhos, tokens ou conteudo
    de entrada.
- Alternative: usar `logger.exception` com mensagem fixa.
  - Rejeitada porque o log formatado inclui `exc_info`, traceback, tipo da
    excecao e `str(exc)`, podendo vazar tokens, caminhos e dados do usuario.
- Alternative: capturar excecoes no motor de engenharia.
  - Rejeitada porque a mitigacao e de apresentacao e nao deve engolir falhas do
    dominio.

## Reversal Plan

Remover `presentation/error_handling.py`, restaurar os blocos de captura da
interface, remover os testes novos e retirar a documentacao da fase. A reversao
nao exige migracao de dados porque a fase nao altera contratos persistidos.
