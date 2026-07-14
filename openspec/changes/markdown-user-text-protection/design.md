# Design

## Affected Files

- File: `src/eletrocopilot/infrastructure/reports/formatting.py`
- File: `src/eletrocopilot/infrastructure/reports/markdown.py`
- File: `src/eletrocopilot/infrastructure/reports/materials_markdown.py`
- File: `src/eletrocopilot/infrastructure/reports/consolidated_markdown.py`
- File: `tests/unit/infrastructure/test_report_formatting.py`
- File: `tests/integration/test_markdown_user_text_protection.py`
- File: `docs/fase-22b3.md`
- File: `docs/roadmap.md`
- File: `mkdocs.yml`

## Flow

1. O motor de engenharia produz entidades, resultados e ledgers como antes.
2. A camada de relatorio recebe objetos estruturados prontos.
3. O renderer monta headings, listas e tabelas internas do sistema.
4. Cada valor influenciado pelo usuario passa pela politica central antes de
   entrar no Markdown.
5. O documento final mantem estrutura interna e mostra o valor do usuario como
   texto literal.

## Protection Policy

`escape_markdown_user_text` e a funcao base para valores nao confiaveis.
`escape_markdown_inline_text` e `escape_markdown_table_cell` reutilizam a mesma
politica e existem para deixar o contexto explicito no codigo.

A politica:

- normaliza tabs e quebras de linha para espaco simples;
- neutraliza caracteres de Markdown sensiveis com escape;
- converte `<`, `>` e `&` para entidades seguras;
- quebra autolinks residuais por escape explicito de pontuacao em `http(s)://`,
  `www.` e e-mails;
- nao remove conteudo;
- nao e aplicada ao documento completo.

## Autolink Residual Strategy

A microcorrecao 22B.3a evita caracteres invisiveis e evita envolver todos os
valores em codigo inline. A estrategia escolhida e quebrar o token reconhecido
automaticamente pelo renderer Markdown:

- `https://` recebe escape antes de `:`;
- `http://` recebe escape antes de `:`;
- `www.` recebe escape antes de `.`;
- e-mail recebe escape antes de `@`.

O texto-fonte deixa de conter URL ou e-mail continuo, enquanto a renderizacao
Markdown tende a mostrar a pontuacao original ao usuario.

## Field Mapping

| Campo | Origem | Relatorio onde aparece | Contexto Markdown | Funcao de protecao |
| --- | --- | --- | --- | --- |
| `Projeto.nome` | Interface/JSON local | Memorial, levantamento, consolidado | Lista inline | `escape_markdown_user_text` |
| `Ambiente.nome` | Interface/JSON local | Memorial, levantamento, consolidado | Celula de tabela | `escape_markdown_table_cell` via `markdown_table` |
| `Ambiente.nome` | Interface/JSON local | Consolidado | Texto inline derivado no levantamento resumido | `escape_markdown_user_text` |
| `Carga.nome` | Interface/JSON local | Memorial, levantamento, consolidado | Celula de tabela e descricao derivada | `escape_markdown_table_cell` via `markdown_table` |
| `Carga.nome` | Interface/JSON local | Consolidado | Texto inline de carga especifica | `escape_markdown_user_text` |
| `PreliminaryMaterialItem.descricao` | Derivado de ambiente/carga | Levantamento, consolidado | Celula de tabela ou texto inline | `escape_markdown_table_cell` ou `escape_markdown_user_text` |
| `PreliminaryMaterialItem.ambiente` | Derivado de ambiente | Levantamento, consolidado | Celula de tabela ou texto inline | `escape_markdown_table_cell` ou `escape_markdown_user_text` |
| `PreliminaryMaterialItem.observacao` | Derivado e futura entrada textual | Levantamento | Celula de tabela | `escape_markdown_table_cell` via `markdown_table` |
| `CalculationLedger.contexto` | Interno, pode conter projeto/ambiente | Memorial, consolidado | Heading de apendice | `escape_markdown_user_text` |
| `CalculationStep.titulo` | Interno, pode conter carga | Memorial, consolidado | Item de lista | `escape_markdown_user_text` |

## Architecture

A protecao permanece em `infrastructure/reports` porque o risco nasce na
renderizacao Markdown. O dominio, os DTOs e o JSON continuam armazenando o texto
original validado. Isso preserva reversibilidade, evita mutacao de dados e
mantem o mesmo comportamento para calculos e exportacoes nao Markdown.

## Alternatives Considered

- Alternative: escapar o documento Markdown completo.
  - Rejeitada porque quebraria headings, tabelas, listas e apendices internos.
- Alternative: sanitizar no DTO ou dominio.
  - Rejeitada porque alteraria dados de entrada e persistencia JSON.
- Alternative: remover caracteres especiais.
  - Rejeitada porque apaga conteudo informado pelo usuario.
- Alternative: usar dependencia externa de sanitizacao Markdown.
  - Rejeitada porque a necessidade atual e pequena e controlada.

## Risks

- Risk: um novo campo de usuario pode ser adicionado a relatorios futuros sem
  passar pela politica.
- Risk: textos ja escapados pelo usuario podem aparecer com barras extras, o que
  e aceitavel para preservar literalidade.
- Risk: a politica nao e um sanitizador HTML completo; ela e limitada aos
  renderizadores Markdown atuais.
- Risk: APPSEC-003 depende de nova validacao remota para confirmar que o
  renderer da beta nao produz autolinks residuais.

## Reversal Plan

Reverter as alteracoes nos tres renderizadores e em `formatting.py`, remover os
testes e retirar a documentacao da Fase 22B.3. Nenhum dado persistido precisa
ser migrado porque o texto original nao e alterado.
