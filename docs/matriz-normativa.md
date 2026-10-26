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
| `SRC-NBR5410-MVP` | ABNT NBR 5410 | 2004, versão corrigida 2008 | Núcleo técnico do MVP de baixa tensão | O catálogo oficial lista esta edição em 10/10/2026; ainda requer conferência de emendas, status formal e texto controlado antes de uso profissional |
| `SRC-NR10-CURRENT` | NR-10 | Texto oficial com última modificação indicada pela Portaria SEPRT nº 915/2019 | Segurança, documentação e responsabilidades | Vigente no período de corte |
| `SRC-NR10-FUTURE-2026` | Portaria MTE nº 737/2026 — nova NR-10 | Publicada em 2026, com vigência futura em 01/06/2027 | Planejamento de transição normativa | Futura; não aplicar como vigente |
| `SRC-EDP-INDIVIDUAL-ES` | EDP `PT.DT.PDN.00061` | Versão 13, publicada em 30/04/2026 | Fornecimento em tensão secundária para edificações individuais no Espírito Santo | Listada na página oficial da EDP; revisar cláusulas pertinentes e confirmar aplicabilidade à distribuidora/localidade do projeto |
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
- [EDP — página de normas e padrões técnicos](https://www.edp.com.br/normas-e-padroes-tecnicos/) — lista PT.DT.PDN.00061, versão 13, publicada em 30/04/2026; o PDF oficial é [PT.DT.PDN.00061 V13](https://www.edp.com.br/Ginp/Download/PT.DT.PDN.00061_V13.pdf);
- [Catálogo ABNT](https://www.abntcatalogo.com.br/) — lista ABNT NBR 5410:2004 Versão Corrigida:2008 em 10/10/2026. A listagem não substitui a conferência de emendas, status formal nem consulta ao texto controlado.

## Cobertura de capacidades

| ID | Capacidade | Política/regra atual | Implementação principal | Evidência | Estado |
| --- | --- | --- | --- | --- | --- |
| `CAP-PROJECT-DATA` | Projeto, ambientes e cargas | Contratos internos e limites operacionais | domínio, DTOs, Pydantic e JSON | testes unitários, integração e AppTest | `SUPPORTED` |
| `CAP-LIGHTING` | Previsão mínima de iluminação | Política residencial versionada | motor de previsão | Ledger e casos de referência | `SUPPORTED` no escopo declarado |
| `CAP-TUG-QUANTITY` | Quantidade mínima de TUG | Política versionada; cozinha/serviço usa perímetro de 3,5 m; salas/dormitórios usam perímetro de 5 m | motor de previsão | Ledger e casos de referência | `PARTIAL`; não modela as duas tomadas sobre a bancada da pia. A norma permite que estejam no mesmo ponto ou em pontos distintos, enquanto o sistema só conta pontos e não recebe geometria |
| `CAP-TUG-POWER` | Potência atribuída às TUG | Política residencial versionada; primeiro grupo de maior potência usa 3 pontos até 6 no conjunto abrangido e 2 quando excede 6 | previsão de carga do projeto | Ledger registra quantidade mínima, origem declarada/estimada, total abrangido, presença de estimativa, regra e potência | `SUPPORTED` como previsão preliminar por projeto; total declarado de pontos é usado quando informado, sem inferir pontos a partir de cargas TUG legadas; cálculo isolado mantém o critério padrão de 3 pontos |
| `CAP-SPECIFIC-LOADS` | Cargas específicas declaradas | Potência informada pelo usuário | agregação determinística | Ledger e casos de referência | `SUPPORTED` |
| `CAP-CIRCUIT-GROUPING` | Divisão lógica de circuitos | Iluminação, TUG e carga específica | `engineering/circuits/residential.py` | testes e snapshots | `PARTIAL` |
| `CAP-TUG-SEGREGATION` | Separação geral × cozinha/serviço | Ruleset residencial `v0.13`; categorias e entradas JSON `1.4` | Fase 23J, ampliada para cozinha-área de serviço e análogos classificados manualmente | regressão sala/cozinha/lavanderia e novas categorias | `SUPPORTED` como política preliminar |
| `CAP-CURRENT` | Corrente aparente por circuito | Potência aparente ÷ tensão resolvida | motor de corrente, `engineering/currents/connection_voltage.py`, `engineering/currents/connection_current.py`, `engineering/currents/connection_plan.py`, `engineering/currents/connection_reproducible.py` e apresentação Streamlit | Ledger, casos, snapshots, testes de cálculo conforme plano/estado reproduzível e regressões de apresentação | `PARTIAL`; Fases 24C-1 a 24C-5 integram tensão e corrente para ligações 1F+N e 2F suportadas, plano explícito, estado reproduzível e apresentação separada do caminho histórico; corrente trifásica permanece pendente |
| `CAP-VOLTAGE-PROVENANCE` | Origem da tensão usada | Precedencia interna registrada e resolucao estrutural pela ligacao | ruleset, Ledger, `engineering/currents/connection_voltage.py`, `engineering/currents/connection_current.py`, `engineering/currents/connection_plan.py`, `engineering/currents/connection_reproducible.py` e apresentação Streamlit | manifesto, Ledger, identidade reproduzível e regressões de apresentação | `PARTIAL`; a tensão resolvida pela ligação participa do cálculo conforme plano, integra o estado reproduzível e é apresentada explicitamente no caminho conforme ligação; o caminho histórico permanece separado e o escopo normativo global continua parcial |
| `CAP-GOVERNANCE-GATE` | Gate da fundação | Identidade, evidências, ruleset, achados e revisão humana | `engineering/review/governance.py` | testes e tela Revisar projeto | `SUPPORTED`; gate histórico pré-24A preservado com resultado registrado e apresentação contextualizada; não é um gate operacional atual nem define a próxima fase do desenvolvimento |
| `CAP-CONDUCTOR-CRITERIA` | Critérios de instalação | Dados informados pelo projeto | preparação de condutores | Ledger e bloqueios | `PARTIAL` |
| `CAP-CONDUCTOR-SIZING` | Seção final de condutor | Política padrão bloqueada | estrutura existente | bloqueios explícitos | `BLOCKED` |
| `CAP-SUPPLY` | Sistema de alimentação | Contrato estrutural completo no escopo da Fase 24A: domínio, aplicação, assinatura, fingerprint, JSON `1.1` e interface visual; sem ligação de circuitos ou balanceamento | domínio, aplicação, flow, proveniência, JSON e Streamlit | testes das Fases 24A-1, 24A-2A, 24A-2B e 24A-3 | `SUPPORTED` |
| `CAP-CIRCUIT-CONNECTION` | Ligacao e polos | Contrato estrutural, plano deterministico, estado reproduzivel/frescor, interface manual e persistencia JSON `1.2` implementados nas Fases 24B; Fases 24C-1 a 24C-5 integram resolução de tensão, corrente, plano, estado reproduzível e apresentação nas topologias suportadas | `domain/entities/ligacao_circuito.py`, `engineering/circuits/connections.py`, `engineering/provenance/residential_connections.py`, `engineering/currents/connection_voltage.py`, `engineering/currents/connection_current.py`, `engineering/currents/connection_plan.py`, `engineering/currents/connection_reproducible.py` e camada Streamlit | testes de ligação, plano, proveniência/frescor, persistência JSON, corrente conforme plano, integração reproduzível e regressões de apresentação | `PARTIAL`; corrente conforme ligação cobre 1F+N e 2F suportados e possui apresentação explícita; corrente trifásica e polos de proteção permanecem pendentes; seleção manual e sugestão de balanceamento são descritas em `CAP-PHASES` |
| `CAP-PHASES` | Seleção e balanceamento de fases | Agregação e métricas descritivas por fase; sugestão determinística para circuitos monofásicos elegíveis, incluindo base fixa no score e nos totais antes/depois, com aplicação sob confirmação humana | Fases 24D–24F e reconciliação 24G; `engineering/balancing/phase_currents.py`, `phase_imbalance.py`, `phase_suggestion.py`, `phase_application.py` e apresentação Streamlit | testes de agregação, métricas, sugestão, aplicação e presenter; detalhes abaixo | `PARTIAL`; implementado no escopo monofásico declarado, sem corrente trifásica, limite normativo de desequilíbrio ou seleção de proteções |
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

## Evidências de seleção e balanceamento de fases

O estado de `CAP-PHASES` descreve a implementação das Fases 24D–24F;
não constitui aprovação normativa nem encerra o parecer pendente da G7.

- **24D:** agregação das correntes já calculadas e métricas descritivas,
  com seleção manual de fases e indicação de resultados desatualizados.
- **24E:** sugestão determinística para circuitos monofásicos elegíveis;
  busca exata até 12 circuitos e heurística acima desse limite, sem garantia
  de ótima global no caminho heurístico.
- **24F:** aplicação somente após confirmação humana, com revalidação da
  identidade do estado e do plano de origem. A sessão recebe o novo plano,
  invalida os resultados anteriores e exige nova geração. O plano pode ser
  preservado pela exportação JSON normal; a aplicação não grava um arquivo
  automaticamente nem persiste a sugestão como resultado derivado.

Evidências executáveis: `test_phase_current_aggregation.py`,
`test_phase_imbalance_metrics.py`, `test_phase_suggestion.py` e
`test_phase_application.py`, em `tests/unit/engineering/`, e
`tests/unit/presentation/test_streamlit_phase_balance_presenter.py`.
Os contratos e limites estão detalhados em [Fase 24D](fase-24d-5.md),
[Fase 24E](fase-24e.md) e [Fase 24F](fase-24f.md).

A reconciliação 24G inclui contribuições fixas de circuitos calculados no
score do plano completo. Ligações 2F fixas contribuem a ambas as fases, de
acordo com o agregador descritivo. A comparação antes/depois vem da camada
técnica e representa soma de magnitudes estimadas. Os estados normativos desta
matriz permanecem iguais; detalhes em [Fase 24G](fase-24g.md).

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

- revisar as cláusulas pertinentes da `PT.DT.PDN.00061` versão 13 e confirmar aplicabilidade à distribuidora/localidade do projeto;
- confirmar no Catálogo ABNT o status das normas de desenho;
- definir o documento vigente de simbologia;
- registrar transição da NR-10 atual para o texto com vigência em 2027;
- revisar fontes de dispositivos quando começarem as fases de proteção;
- manter PDFs licenciados fora do repositório.
