# Specification — EC-05

## Requisitos

- R1: datetime com `utcoffset()` definido é apresentado em UTC, com rótulo UTC
  explícito, independentemente do offset de origem ou fuso do servidor.
- R2: datetime sem fuso (`tzinfo` ausente ou `utcoffset()` retornando None)
  preserva seus componentes e exibe `(fuso não informado)`. Não presumir o
  fuso local nem converter implicitamente esses valores.
- R3: None permanece `Não informado`. Manter precisão de exibição em minutos,
  sem arredondar segundos para o minuto seguinte.
- R4: converter apenas a representação. Não modificar `gerado_em`, o pacote,
  entrada JSON, assinatura estrutural, resultado ou data técnica do Ledger.
- R5: o relatório consolidado usa o helper central; nenhuma cópia de lógica
  de fuso é introduzida na UI. Documentar que UTC é o horário de referência.
- R6: sem dependência nova, migração, regra elétrica ou mudança de segurança.

## Critérios de aceitação

- [x] UTC recebe rótulo explícito.
- [x] O mesmo instante em UTC e UTC-03 gera a mesma saída em UTC.
- [x] Offset positivo não inteiro (por exemplo +05:30) é convertido corretamente.
- [x] Virada de dia, mês e ano é testada com valores esperados literais.
- [x] Datetimes sem fuso não são rotulados como UTC.
- [x] `tzinfo` com offset indefinido recebe a mesma política de fuso desconhecido.
- [x] None e comportamento de minutos permanecem definidos.
- [x] `gerado_em` permanece igual após renderizar o pacote.
- [x] Snapshot muda somente na indicação/representação da data esperada.
- [x] Testes existentes, Black, Ruff, MyPy e MkDocs strict passam.
- [x] Diff e roteiro de QA são revisados antes de commit.
- [ ] QA posterior no beta confere o rótulo na data de geração após integração.

## Compatibilidade

Sem alteração de schema, cálculos ou persistência. A mudança visível intencional
é a identificação de fuso e a normalização de datas aware para UTC. Datas naive
continuam representadas por seus próprios componentes, com aviso explícito.

## Erros e estados

Não criar estados ou bloqueios adicionais. Tipos aceitos continuam datetime ou
None. Erros de tzinfo inválido fora desses contratos não devem ser ocultados por
captura genérica. Sem consulta ao relógio ou ao ambiente no formatador.

## Aprovação

Contrato e criação da branch autorizados pelo usuário nesta conversa. Commit,
publicação de PR e integração ainda exigem as autorizações específicas.
