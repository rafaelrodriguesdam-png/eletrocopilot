# EC-05 — Fuso explícito na data do relatório

## Problema confirmado

Base main: `584b225e431576919c50c2313c5f1ccf26a257fc` (EC-04 integrado).
A UI gera `datetime.now(UTC)`, mas o formatador usa apenas `strftime`, sem
indicar fuso. Um instante às 01:48 UTC do dia 28 aparece com data diferente de
sua representação às 22:48 UTC-03 do dia 27, sem esclarecer a diferença.
O formato brasileiro de data não implica conversão para o horário brasileiro.

## Resultado proposto

Para datetimes com fuso, normalizar somente a apresentação para UTC e mostrar
`DD/MM/AAAA às HH:MM UTC`. Para datetimes sem fuso conhecido, preservar os
componentes recebidos e mostrar `DD/MM/AAAA às HH:MM (fuso não informado)`.
Ausência de data continua `Não informado`.

Exemplos de aceite:

| Entrada | Saída proposta |
| --- | --- |
| 28/10/2026 01:48 UTC | 28/10/2026 às 01:48 UTC |
| 27/10/2026 22:48 UTC-03 | 28/10/2026 às 01:48 UTC |
| 28/10/2026 01:48 sem fuso | 28/10/2026 às 01:48 (fuso não informado) |
| None | Não informado |

## Escopo

Helper de apresentação, testes de datas e relatório consolidado, snapshot
correspondente e documentação/roteiro de QA.

## Fora do escopo

Seleção de fuso pelo usuário, conversão automática para São Paulo, uso do fuso
do navegador/servidor, nova dependência de tzdata, datas técnicas do motor,
JSON, assinaturas, cálculos, EC-06 e EC-07.

## Riscos e decisão

UTC pode ter data diferente da data local brasileira; o rótulo explicita essa
política. Não inferir UTC ou o horário local para datetimes ingênuos. Preservar
o instante original e não alterar timestamps para corrigir sua apresentação.

## Aprovação

Contrato e criação da branch `fix/explicit-report-timezone` aprovados pelo usuário
nesta conversa. Implementação local concluída na base informada. Commit, PR e integração mantêm os gates próprios do AGENTS.md.
