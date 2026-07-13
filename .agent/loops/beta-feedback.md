# Beta Feedback Loop

## Trigger

Feedback received from a private beta tester.

## Objective

Classify, reproduce and convert valid feedback into a specification before
implementation. This loop does not implement corrections.

## Inputs

- Feedback report.
- Branch or commit tested.
- Fictitious data used.
- Screenshots or reproduction steps when available.

## Permissions

- Read reports and documentation.
- Reproduce locally with fictitious data.
- Draft a future specification.

## Prohibitions

- Do not treat unreproduced feedback as confirmed bug.
- Do not access tester personal data.
- Do not implement corrections.
- Do not deploy.
- Do not commit or push.

## Cycle

1. Receive feedback.
2. Classify impact.
3. Reproduce locally.
4. Confirm or reject.
5. Create specification for confirmed work.
6. Propose a regression test.
7. Request human approval.
8. Deliver the approved specification to the implementation loop.

## Checks

- Evidence exists.
- Impact is classified.
- Scope is clear.
- Future implementation has a proposed test path.

## Impact Classification

- BLOQUEADOR.
- ALTO.
- MEDIO.
- BAIXO.
- SUGESTAO.

## Stop Rule

Stop when the issue cannot be reproduced, lacks evidence, needs personal data or
belongs outside the current product scope.

## Final States

- CONFIRMADO PARA ESPECIFICACAO.
- NAO REPRODUZIDO.
- FORA DO ESCOPO.
- PRECISA DE DECISAO HUMANA.

## Required Output

Feedback classification, reproduction status, proposed specification and next
human decision.
