# Design — EC-05

## Isolamento

Snapshot `fix_ec05` a partir da EC-04 integrada. Branch autorizada e confirmada:
`fix/explicit-report-timezone`, base `584b225e431576919c50c2313c5f1ccf26a257fc`.
A única ação Git mutável até esta revisão foi a criação autorizada da branch.

## Arquivos candidatos

- `src/eletrocopilot/infrastructure/reports/formatting.py`
- `tests/unit/infrastructure/test_report_formatting.py`
- `tests/integration/test_consolidated_report_package.py`
- `tests/snapshots/consolidated_report_simple.md`
- `docs/interface-qa.md`
- Documentação OpenSpec desta fase.

## Fluxo

1. None retorna o rótulo existente.
2. Verificar se há offset conhecido antes de converter.
3. Para offset conhecido, usar conversão da biblioteca padrão para UTC e
   formatar com o sufixo UTC.
4. Para offset desconhecido, formatar os componentes e indicar fuso desconhecido.
5. O renderizador consolidado continua recebendo o timestamp original pronto.

## Arquitetura e dados

Somente infrastructure/reports conhece a política de exibição. O relógio e os
instantes produzidos pelo fluxo técnico continuam iguais. Nenhuma importação
nova de infraestrutura em domínio ou engenharia. Sem ZoneInfo ou tzdata.

## Alternativas consideradas

- São Paulo: válida, mas exige escolher um fuso local e tratar sua disponibilidade;
  não é necessário para eliminar a ambiguidade nesta fase.
- Preservar offset de origem: válido, mas produz horários diferentes para o mesmo
  instante; UTC fornece apresentação uniforme para auditoria.
- Acrescentar UTC sem verificar o offset: incorreto para entradas aware não UTC
  ou datetimes sem fuso.

## Reversão

Diff isolado sem migração de dados. Qualquer reversão Git requer aprovação
específica; não mudar timestamps armazenados para reverter a apresentação.
