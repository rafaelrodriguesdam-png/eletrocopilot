# Revisão antes da publicação — EC-01

## Resultado
Planos parciais válidos contendo apenas ligação entre duas fases mantêm correntes, métricas, rastreabilidade e acesso ao editor. A ausência de circuitos monofásicos calculados produz um aviso informativo, sem pedir uma sugestão impossível. Falhas da sugestão ficam isoladas; detalhes internos não são exibidos.

## Base e publicação proposta
- Base: main `34dd8ff2f6a7ad9707e1e42ac625dc8b5cac1999`, reconferida na API em 28/10/2026.
- Branch proposta, ainda não criada: `fix/phase-suggestion-without-monophase`.
- Preparação em cópia isolada; nenhum commit, push, PR ou deploy realizado.

## Diff real
Dois arquivos de produção: `presentation/streamlit/app.py` e `presentation/error_handling.py`. Um arquivo novo de regressões: `test_streamlit_phase_suggestion_failure_isolation.py`. Documentação OpenSpec desta mudança. Motor, regras elétricas, schemas e persistência permanecem fora do diff.

## Requisitos e testes
| Requisito | Evidência |
|---|---|
| R1/R2 — plano válido e editor acessível | Teste nas páginas overview/circuits; corrente de 10 A em 220 V; pendências preservadas; resultado e plano iguais aos originais; remoção do plano executada |
| R3 — falhas contidas e seguras | 12 combinações: duas páginas × três etapas (sugestão, construção da apresentação e renderização) × erro esperado/inesperado; ausência de token/caminho no UI/log; identificador seguro da operação |
| R4 — compatibilidade | Testes existentes de mistura de circuitos fixos, confirmação/cancelamento, estado desatualizado e bloqueio trifásico; suíte completa e combinação com EC-02 |

O teste do defeito falhou antes da correção. Os 14 casos novos passaram após o ajuste. O teste combinado com as novas dependências passou: 1.441 aprovados, 24 ignorados. Verificação isolada final registrada em tasks.md.

## Limites e QA manual
Os testes usam dados fictícios e AppTest. A beta ainda não executa este diff. Após publicação e CI, conferir manualmente: carregar demonstração, gerar resultados, salvar somente CIR-ESP-01 em F1+F2; conferir corrente/aviso, salvar/editar/remover plano e confirmar que circuitos pendentes não são associados automaticamente. Conferir também plano misto e confirmação de sugestão.

## Gate
Implementação autorizada pelo usuário em 28/10/2026. Revisão humana do diff ainda pendente. AGENTS.md exige essa revisão antes do commit; integração na main e deploy exigem autorização específica.
