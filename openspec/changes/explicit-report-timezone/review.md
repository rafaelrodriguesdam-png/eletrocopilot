# Revisão EC-05 — fuso explícito no relatório

Base: `584b225e431576919c50c2313c5f1ccf26a257fc`.
Branch autorizada e confirmada: `fix/explicit-report-timezone`.
Estado: pronta para revisão humana antes de commit.

## Resultado

`format_datetime_br` normaliza instantes com offset conhecido para UTC e
acrescenta o rótulo UTC. Datetimes ingênuos ou tzinfo com offset indefinido
mantêm os componentes e recebem `(fuso não informado)`. None continua
`Não informado`. Segundos não são arredondados para o próximo minuto.

Exemplo: 27/10/2026 22:48 UTC-03 aparece como
`28/10/2026 às 01:48 UTC`, o mesmo instante. O relatório não passa a usar
implicitamente o fuso brasileiro, do navegador ou do servidor.

A mudança produtiva está somente no helper de infrastructure/reports.
O relatório continua utilizando o helper existente; não houve mudança na UI,
relógio, timestamp canônico ou estrutura de persistência.

## Matriz de requisitos e testes

| Requisito | Evidência |
| --- | --- |
| R1 | UTC, UTC-03, +05:30, igualdade de instantes e viradas de dia/mês/ano |
| R2 | datetime naive e tzinfo com utcoffset=None, sem presunção de UTC |
| R3 | None e segundos/microssegundos sem arredondamento |
| R4 | Renderizador real preserva identidade do timestamp, projeto, memorial e materiais |
| R5 | AppTest da tela real exige data com rótulo UTC; roteiro de QA atualizado |
| R6 | Comparação de arquivos: domínio, aplicação, engenharia, normas, apresentação, schemas e dependências idênticos |

## Validação

- Baseline focado: 88 passaram.
- Código original: 14 falhas reproduzidas após adicionar os casos e fortalecer
  o teste existente; 13 são casos novos que falham antes da correção.
- 16 casos novos adicionados: 11 unitários, 4 do renderizador, 1 AppTest.
- Suite completa: **1498 passaram, 24 ignorados**, em 71,80 s.
- Os 24 ignorados exigem PowerShell para testar scripts/git-flow.ps1.
- Black: 245 arquivos formatados; Ruff sem problemas.
- MyPy: sem problemas em 244 arquivos.
- MkDocs strict passou.
- Snapshot: uma única linha muda, acrescentando `UTC` à data fixa.
- Whitespace do diff conferido.

O tzinfo fictício de teste implementa os três métodos abstratos; a verificação
focada final cobre essa fixture após o ajuste de tipagem. Não houve mudança
produtiva após a execução da suíte completa.

## Riscos e limites

UTC pode corresponder a outro dia no calendário local; o rótulo torna isso
explícito. Não há seletor de fuso local nem dependência de tzdata.
Nenhum cálculo elétrico, norma, tabela, schema ou entrada JSON foi alterado.
QA local via AppTest e renderizadores passou; QA do beta aguarda integração.

## Próximas aprovações

O usuário aprovou o contrato e a criação da branch. O AGENTS.md exige revisão
humana do contrato, diff, requisitos, testes e documentação antes de commit.
Solicitar autorização específica para commit e abertura de PR. Integração
à main e atualização do beta permanecem etapas posteriores.
