# Revisão da correção de pontos previstos da G7

## Escopo e base

Contrato aprovado pelo usuário em 20/10/2026, em
`openspec/changes/g7-declared-outlet-points/`. Base remota conferida:
`e7bb2926320f295f4b2786ed2a84db9d89ac2bd7` da PR #51.
Branch de correção: `feat/g7-declared-outlet-points`. A implementação foi
publicada após a autorização do usuário, no commit
`a713727931bc44a2f9b9bda46730584300756076`, pela
[PR #52](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/52),
originalmente em rascunho e baseada na branch da PR #51. A correção foi depois
incorporada por fast-forward à branch da PR #51, após autorização explícita,
no head `6310ba52e471996dcbde0f0aba98a069a2ef7d5d`.

## Comportamento entregue

- O formulário recebe total físico de pontos TUG por ambiente, incluindo os
  mínimos, e justificativa de analogia. Campo vazio mantém origem mínima estimada.
- O motor resolve uma quantidade efetiva por ambiente e usa esse valor na soma
  do grupo, na potência e no circuito, sem somar novamente os pontos declarados.
- Totais inferiores ao mínimo, analogia sem justificativa e coexistência
  ambígua com TUG legada bloqueiam o cálculo com mensagem de ação necessária.
- O Ledger registra mínimo, quantidade efetiva, origem, presença de estimativa
  no conjunto abrangido e justificativa. Relatórios, CSV e lista de materiais
  distinguem pontos declarados de estimativas; não refazem regras elétricas.
- A importação preserva cargas antigas. O editor mantém o tipo original de
  cargas legadas; revisar/cancelar não as remove. A reconciliação depende de
  ação explícita do usuário, sem conversão de unidades de carga em pontos.
- JSON 1.4 adiciona somente entradas. A migração 1.3 para 1.4 insere nulos;
  não inventa totais, justificativas ou resultados. Schemas 1.0 a 1.3 permanecem
  byte a byte iguais à base. O exemplo 1.4 usa somente dados fictícios.
- Quantidade e justificativa participam da assinatura de entrada, fingerprint
  e identidade da divisão. Resultados, planos e sugestões antigos não recebem
  aprovação implícita depois de uma mudança. Planos importados são preservados
  e reavaliados pelo mecanismo normal de frescor.

## Requisito e evidência executável

| Requisitos | Evidência |
| --- | --- |
| R1 e R4 estrutural | `tests/unit/domain/test_declared_outlet_points.py` |
| R2 a R8 no motor | `tests/unit/engineering/test_declared_tug_forecast.py` |
| R7 e segregação | Casos de cozinha e cozinha integrada no teste acima; `test_circuit_division.py` |
| R9 e contratos históricos | `test_project_json_1_4_runtime.py`, `test_json_compatibility.py` e testes de schemas |
| R10 e identidades | `test_each_input_invalidates_session_fingerprint_and_division_identity` e regressões existentes de plano/sugestão |
| UI e preservação após erro | `tests/unit/presentation/test_streamlit_declared_tug.py` |
| Relatórios e CSV | Teste `test_reports_and_csv_show_resolved_origin_and_escape_analogy_text`, integrações e snapshots |
| Reconciliação legada | Testes de importação, bloqueio e remoção explícita no motor, JSON e AppTest |

Os casos principais verificam cozinha com três pontos e três banheiros
(seis no grupo, 1.800 VA na cozinha), quatro pontos na mesma cozinha
(sete no grupo, 1.400 VA) e três pontos com quatro banheiros
(sete no grupo, 1.300 VA). Pontos da sala não alteram o grupo abrangido.

## Identidade e segurança

A política efetiva passa de v0.12 para v0.13. O manifesto registra a resolução
dos pontos, reconciliação, justificativa obrigatória e escolha automática do
critério alternativo. Hashes esperados e snapshots foram atualizados por essa
mudança identificada; as derivações e os resultados aritméticos das oito
fixtures de referência independentes não foram alterados.

A justificativa é tratada como texto de usuário. Tabelas Markdown e CSV usam
as proteções existentes contra marcação e fórmulas. Os novos bloqueios de
entrada usam exceção específica com mensagem escapada na UI; erros inesperados
continuam no tratamento seguro existente.

## Limites da entrega

Não há geometria, posicionamento da bancada, cálculo de demanda, escolha de
cabos ou proteções. O cálculo isolado de um ambiente continua sem conhecer o
total do projeto. A aplicação automática da alternativa é escolha explícita da
política do MVP. Sem total declarado, a saída permanece estimativa.

Esta implementação não conclui o parecer profissional. O aceite acadêmico
posterior e a decisão de continuidade estão registrados ao final deste documento.
A validação automatizada e a autorização de implementação são evidências
distintas da aprovação normativa final e da autorização de publicação.

## Validação final local

Em 20/10/2026, Python 3.13.16: **1.408 testes aprovados e 24 ignorados**.
Black, Ruff, MyPy e build estrito do MkDocs aprovados. O patch foi conferido
contra a base remota sem erros de whitespace. A suíte inclui 55 casos novos
em relação aos 1.353 testes aprovados da base.

## Validação remota e pendências

A [CI #166](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/39442045413)
foi aprovada no commit `a713727`: **1.432 testes aprovados**, sem testes
ignorados. Importação da interface, Black, Ruff, MyPy e MkDocs estrito também
passaram. A contagem local acima é mantida como evidência daquela execução.
Os hashes dos blobs dos 55 arquivos publicados correspondem ao pacote revisado.

A PR #52 foi incorporada à branch da PR #51 por fast-forward. A CI #168
foi aprovada no head consolidado `6310ba52`: 1.432 testes aprovados, sem
ignorados; importação da interface, Black, Ruff, MyPy e MkDocs estrito aprovados.
Os cenários manuais acompanhados e a aprovação acadêmica foram registrados nas
PRs #51 e #52. `main` não foi alterada.

O usuário declarou **Aprovado** para o grupo: Lyandra Pereira Costa, Micaele de
Almeida Lope, Pedro Henrique de Souza Oliveira e Rafael Rodrigues Damião,
estudantes do curso técnico em Eletrotécnica. O registro transcreve a declaração
do usuário; não coleta assinaturas individuais nem atribui registro profissional.
A avaliação cobre os cenários funcionais acompanhados; o SHA exato do aplicativo
implantado não foi conferido na interface. A revisão profissional segue pendente.

## Decisão de continuidade acadêmica — 20/10/2026

Por decisão expressa do usuário, o parecer profissional permanece pendente para
eventual uso profissional, sem bloquear o desenvolvimento do protótipo acadêmico.
O aceite acadêmico não aprova a revisão normativa nem declara conformidade integral.
Os bloqueios do motor, as fontes pendentes e as limitações permanecem vigentes.
Publicação e integração em `main` exigem autorização específica.
