# Matriz normativa e de cobertura

## Objetivo

Esta matriz registra quais fontes são adotadas, quais capacidades estão
implementadas e quais continuam pendentes. Ela não substitui a leitura das
fontes oficiais nem constitui declaração de conformidade.

## Estados

| Estado | Significado |
| --- | --- |
| `SUPPORTED` | Implementado e coberto no escopo declarado |
| `PARTIAL` | Implementação incompleta ou preliminar |
| `BLOCKED` | Deliberadamente bloqueado por ausência de dados ou dependências |
| `PLANNED` | Planejado, ainda sem implementação |
| `OUT_OF_SCOPE` | Fora do escopo residencial atual |
| `HISTORICAL` | Somente referência histórica |
| `PENDING_SOURCE_REVIEW` | Fonte ou edição ainda precisa de conferência formal |

## Registro de fontes

| ID | Fonte | Edição/situação adotada | Papel no projeto | Estado |
| --- | --- | --- | --- | --- |
| `SRC-NBR5410-MVP` | ABNT NBR 5410 | 2004, versão corrigida 2008 | Núcleo técnico do MVP de baixa tensão | Referência adotada; conferir catálogo antes de uso profissional |
| `SRC-NR10-CURRENT` | NR-10 | Texto oficial com última modificação indicada pela Portaria SEPRT nº 915/2019 | Segurança, documentação e responsabilidades | Vigente no período de corte |
| `SRC-NR10-FUTURE-2026` | Portaria MTE nº 737/2026 — nova NR-10 | Publicada em 2026, com vigência futura em 01/06/2027 | Planejamento de transição normativa | Futura; não aplicar como vigente |
| `SRC-EDP-INDIVIDUAL-ES` | EDP `PT.DT.PDN.00061` | Versão 13, publicada em 30/04/2026 | Fornecimento em tensão secundária para edificações individuais | Documento oficial ainda precisa ser incorporado à revisão por cláusula |
| `SRC-EDP-COLLECTIVE` | EDP `PT.DT.PDN.00052` | Versão 8 | Edificações coletivas | `OUT_OF_SCOPE` para o MVP residencial individual |
| `SRC-NBR5444-HIST` | ABNT NBR 5444:1989 | Documento histórico | Convenções tradicionais de símbolos | `HISTORICAL`; não usar como norma vigente |
| `SRC-DRAWING-16752` | ABNT NBR 16752 | Edição e status a confirmar no catálogo | Apresentação de folhas e documentos gráficos | `PENDING_SOURCE_REVIEW` |
| `SRC-DRAWING-8402` | ABNT NBR 8402 | Edição e status a confirmar no catálogo | Escrita técnica | `PENDING_SOURCE_REVIEW` |
| `SRC-DRAWING-10067` | ABNT NBR 10067 | Edição e status a confirmar no catálogo | Princípios gerais de representação | `PENDING_SOURCE_REVIEW` |
| `SRC-SYMBOLS-CURRENT` | Documento vigente de simbologia elétrica | Ainda não definido | Símbolos e legenda de plantas e diagramas | `PENDING_SOURCE_REVIEW` |
| `SRC-NBR5419-FUTURE` | Série ABNT NBR 5419 | Edição atual a confirmar | SPDA e coordenação relacionada | Futuro módulo separado |
| `SRC-NBR14039-FUTURE` | ABNT NBR 14039 | Edição atual a confirmar | Instalações de média tensão | `OUT_OF_SCOPE`; futuro domínio separado |

Fontes oficiais de status e acompanhamento:

- Ministério do Trabalho e Emprego — página oficial da NR-10;
- Ministério do Trabalho e Emprego — Portaria MTE nº 737/2026;
- EDP — página de normas e padrões técnicos;
- Catálogo ABNT — confirmação de edição, vigência e cancelamento.

## Cobertura de capacidades

| ID | Capacidade | Política/regra atual | Implementação principal | Evidência | Estado |
| --- | --- | --- | --- | --- | --- |
| `CAP-PROJECT-DATA` | Projeto, ambientes e cargas | Contratos internos e limites operacionais | domínio, DTOs, Pydantic e JSON | testes unitários, integração e AppTest | `SUPPORTED` |
| `CAP-LIGHTING` | Previsão mínima de iluminação | Política residencial versionada | motor de previsão | Ledger e casos de referência | `SUPPORTED` no escopo declarado |
| `CAP-TUG-QUANTITY` | Quantidade mínima de TUG | Política residencial versionada | motor de previsão | Ledger e casos de referência | `SUPPORTED` no escopo declarado |
| `CAP-TUG-POWER` | Potência atribuída às TUG | Política residencial versionada | motor de previsão | Ledger e casos de referência | `SUPPORTED` no escopo declarado |
| `CAP-SPECIFIC-LOADS` | Cargas específicas declaradas | Potência informada pelo usuário | agregação determinística | Ledger e casos de referência | `SUPPORTED` |
| `CAP-CIRCUIT-GROUPING` | Divisão lógica de circuitos | Iluminação, TUG e carga específica | `engineering/circuits/residential.py` | testes e snapshots | `PARTIAL` |
| `CAP-TUG-SEGREGATION` | Separação geral × cozinha/serviço | Ruleset residencial `v0.10` | Fase 23J | regressão sala/cozinha/lavanderia | `SUPPORTED` como política preliminar |
| `CAP-CURRENT` | Corrente aparente por circuito | Potência aparente ÷ tensão resolvida | motor de corrente, `engineering/currents/connection_voltage.py`, `engineering/currents/connection_current.py`, `engineering/currents/connection_plan.py` e `engineering/currents/connection_reproducible.py` | Ledger, casos, snapshots e testes de cálculo conforme plano e estado reproduzível | `PARTIAL`; Fases 24C-1 e 24C-2 resolvem tensão e corrente para ligações 1F+N e 2F explicitamente suportadas; a Fase 24C-3 integra o cálculo ao plano e a Fase 24C-4 vincula esse resultado ao estado reproduzível validado; apresentação final e corrente trifásica permanecem pendentes |
| `CAP-VOLTAGE-PROVENANCE` | Origem da tensão usada | Precedencia interna registrada e resolucao estrutural pela ligacao | ruleset, Ledger, `engineering/currents/connection_voltage.py`, `engineering/currents/connection_current.py`, `engineering/currents/connection_plan.py` e `engineering/currents/connection_reproducible.py` | manifesto, Ledger e testes de resolução de tensão, corrente conforme plano e identidade reproduzível | `PARTIAL`; a tensão resolvida pela ligação participa do cálculo conforme plano e a Fase 24C-4 valida que esse cálculo pertence ao fingerprint e ao plano que compõem o estado reproduzível; apresentação permanece pendente |
| `CAP-GOVERNANCE-GATE` | Gate da fundação | Identidade, evidências, ruleset, achados e revisão humana | `engineering/review/governance.py` | testes e tela Revisar projeto | `SUPPORTED`; estado atual requer revisão humana |
| `CAP-CONDUCTOR-CRITERIA` | Critérios de instalação | Dados informados pelo projeto | preparação de condutores | Ledger e bloqueios | `PARTIAL` |
| `CAP-CONDUCTOR-SIZING` | Seção final de condutor | Política padrão bloqueada | estrutura existente | bloqueios explícitos | `BLOCKED` |
| `CAP-SUPPLY` | Sistema de alimentação | Contrato estrutural completo no escopo da Fase 24A: domínio, aplicação, assinatura, fingerprint, JSON `1.1` e interface visual; sem ligação de circuitos ou balanceamento | domínio, aplicação, flow, proveniência, JSON e Streamlit | testes das Fases 24A-1, 24A-2A, 24A-2B e 24A-3 | `SUPPORTED` |
| `CAP-CIRCUIT-CONNECTION` | Ligacao e polos | Contrato estrutural, plano deterministico, estado reproduzivel/frescor, interface manual e persistencia JSON `1.2` implementados nas Fases 24B; Fases 24C-1 e 24C-2 resolvem tensão e corrente nas topologias suportadas; Fase 24C-3 integra o uso elétrico ao plano e a Fase 24C-4 integra o resultado ao estado reproduzível | `domain/entities/ligacao_circuito.py`, `engineering/circuits/connections.py`, `engineering/provenance/residential_connections.py`, `engineering/currents/connection_voltage.py`, `engineering/currents/connection_current.py`, `engineering/currents/connection_plan.py`, `engineering/currents/connection_reproducible.py` e camada Streamlit existente | testes de ligação, plano, proveniência/frescor, persistência JSON, resolução de tensão, corrente conforme plano e integração reproduzível | `PARTIAL`; corrente reproduzível conforme plano cobre 1F+N e 2F suportados; corrente trifásica, apresentação final e polos de proteção permanecem pendentes |
| `CAP-PHASES` | Seleção e balanceamento de fases | Ainda não definido | Fases 24D–24E | — | `PLANNED` |
| `CAP-BREAKER` | Disjuntor | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-DR-RCBO` | DR e RCBO | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-DPS` | DPS | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-VOLTAGE-DROP` | Queda de tensão | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-SHORT-CIRCUIT` | Curto-circuito presumido | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-CONDUIT` | Eletrodutos | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-GROUNDING` | Aterramento completo | Ainda não definido | futuro | — | `PLANNED` |
| `CAP-LOAD-SCHEDULE` | Quadro de cargas executivo | Modelo incompleto | futuro | — | `PLANNED` |
| `CAP-SINGLE-LINE` | Diagrama unifilar | Modelo incompleto | futuro | — | `PLANNED` |
| `CAP-FLOOR-PLAN` | Planta elétrica automática | Geometria ainda não modelada | futuro | — | `PLANNED` |
| `CAP-PDF` | PDF técnico | Ainda não implementado | futuro | — | `PLANNED` |
| `CAP-AI-EXPLANATION` | IA explicativa | Portão de aprovação definido | futuro | — | `PLANNED` |
| `CAP-COMPLETE-CONFORMITY` | Declaração de conformidade integral | Proibida no escopo atual | ADR 0007 | avisos e documentação | `OUT_OF_SCOPE` |

## Cadeia exigida para futuras regras

Toda nova capacidade normativa deve ligar:

```text
fonte e edição
→ cláusula/referência controlada
→ interpretação interna
→ política versionada
→ chamada real no motor
→ passo no Calculation Ledger
→ achado normativo
→ apresentação
→ teste
```

Uma regra não deve ser promovida apenas porque existe código ou teste. A revisão
humana e o estado do ruleset continuam necessários.

## Pendências de fonte

- obter e revisar a `PT.DT.PDN.00061` versão 13;
- confirmar no Catálogo ABNT o status das normas de desenho;
- definir o documento vigente de simbologia;
- registrar transição da NR-10 atual para o texto com vigência em 2027;
- revisar fontes de dispositivos quando começarem as fases de proteção;
- manter PDFs licenciados fora do repositório.
