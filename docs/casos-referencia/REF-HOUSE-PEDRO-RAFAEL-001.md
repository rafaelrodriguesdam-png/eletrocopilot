# REF-HOUSE-PEDRO-RAFAEL-001

## Classificação

| Campo | Valor |
| --- | --- |
| Tipo | Caso técnico acadêmico residencial |
| Estado | `IN_REVIEW` |
| Aprovação normativa | Não aprovada |
| Uso atual | Auditoria, documentação e desenho de futuros testes |
| Uso bloqueado | Referência normativa oficial e validação profissional |

## Fontes externas analisadas

Os seguintes materiais foram fornecidos fora do repositório e não devem ser
versionados automaticamente:

- `Pedro henrique e Rafael Rodrigues-Layout1.pdf`;
- `Definitivo.pdf`;
- planilhas de cálculo e divisão de circuitos fornecidas na conversa;
- arquivos DWG originais, quando disponíveis.

Antes de aprovar o caso, a versão definitiva de cada fonte deve receber hash,
data, autoria e revisão.

## Ambientes identificados

A planta arquitetônica apresenta:

- sala de estar;
- cozinha;
- área de serviço;
- banheiro;
- dormitório 1;
- dormitório 2;
- dormitório 3;
- área externa.

A indicação “Área Total 100 m²” permanece ambígua e precisa ser classificada
como área do terreno, construída, coberta ou outra.

## Elementos elétricos observados

A planta elétrica apresenta, visualmente:

- pontos de iluminação;
- interruptores e comandos;
- tomadas;
- cargas específicas;
- trajetos e anotações de circuitos;
- provável quadro de distribuição;
- numeração de circuitos.

A leitura detalhada continua dependente de legenda e tabela oficial de
correspondência.

## Divergências abertas

1. TUG externa: `600 VA` ou `1.000 VA`;
2. chuveiro: `5.000 W` ou `5.500 W`;
3. significado dos `100 m²`;
4. planilha que deve prevalecer;
5. valores corretos de áreas e perímetros convertidos em datas pelo Excel;
6. significado exato da numeração junto aos pontos;
7. correspondência entre números e circuitos;
8. confirmação de que cozinha/serviço compartilha ou não circuito com ambientes gerais;
9. origem de `FCT` e `FCA`;
10. revisão das fórmulas de corrente corrigida e proteção;
11. aprovação ou correção formal pelo professor;
12. distinção consistente entre W, VA, fator de potência e rendimento.

## Achados documentais preliminares

- a planta elétrica não mantém claramente os nomes dos ambientes;
- a orientação difere da planta arquitetônica;
- elementos sanitários e de cozinha ficam pouco legíveis na folha elétrica;
- as anotações estão congestionadas;
- falta legenda completa;
- falta carimbo técnico completo;
- o quadro não está claramente identificado;
- circuitos aparecem principalmente por números;
- a planta isolada não comprova condutores, proteções, DR, DPS, queda de tensão,
  curto-circuito, aterramento ou conformidade integral.

Esses itens são achados de revisão documental e visual, não uma declaração
automática de não conformidade elétrica.

## Preparação para futura fixture

Após saneamento, o caso deverá possuir:

```text
reference_case_id
source_revision
source_hashes
project_input_json
expected_results
expected_findings
ruleset_manifest
calculation_fingerprint
review_state
reviewer
review_date
review_notes
```

## Critérios para aprovação

O caso só poderá avançar para `APPROVED_AS_PROJECT_REFERENCE_CASE` quando:

- todas as divergências de entrada forem resolvidas;
- existir uma versão definitiva da planta e das planilhas;
- as entradas estruturadas forem reproduzíveis;
- os resultados manuais forem revisados;
- as regras usadas forem identificadas;
- o motor e o cálculo revisado concordarem ou a divergência estiver explicada;
- professor ou profissional habilitado registrar a revisão;
- os arquivos fonte possuírem hashes;
- as limitações permanecerem explícitas.
