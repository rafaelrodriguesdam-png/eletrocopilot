# Design

## Affected Files

- File: `src/eletrocopilot/presentation/streamlit/csv_export.py`
- File: `tests/unit/presentation/test_streamlit_csv_export.py`
- File: `docs/fase-22b1.md`
- File: `docs/roadmap.md`
- File: `mkdocs.yml`

## Flow

1. Cada exportador monta suas linhas como ja faz hoje.
2. O exportador chama `_write_csv`.
3. `_write_csv` percorre linhas e celulas.
4. Cada celula passa por `_neutralize_csv_cell`.
5. Somente strings perigosas recebem apostrofo literal.
6. `csv.writer` recebe as linhas neutralizadas e produz o CSV com as mesmas
   opcoes atuais.

## Data and States

A mudanca nao cria estado novo e nao persiste dados. A neutralizacao acontece
somente no momento de produzir os bytes CSV para download.

## Architecture

A alteracao permanece na camada `presentation/streamlit`, onde os CSVs ja eram
renderizados a partir de resultados prontos. O motor de engenharia, dominio,
DTOs, JSON, Markdown e graficos nao participam da neutralizacao.

## Alternatives Considered

- Alternative: neutralizar separadamente em cada exportador.
  - Rejeitada porque aumenta risco de esquecimento em exportacao futura.
- Alternative: confiar nas aspas produzidas pelo CSV.
  - Rejeitada porque aspas do CSV nao impedem interpretacao como formula em
    planilhas.
- Alternative: prefixar com tabulacao.
  - Rejeitada porque tabulacao tambem e prefixo perigoso.
- Alternative: remover caracteres perigosos.
  - Rejeitada porque altera conteudo informado pelo usuario.

## Risks

- Risk: alguns aplicativos podem mostrar o apostrofo literal.
- Risk: futuros exportadores que nao usarem `_write_csv` ficarao fora da
  politica.
- Risk: a estrategia ainda precisa ser validada pelos clientes de planilha
  previstos antes de ampliar a beta.

## Reversal Plan

Reverter a mudanca em `csv_export.py`, remover os testes especificos e retirar a
documentacao da Fase 22B.1. Nenhum dado persistido precisa ser migrado.
