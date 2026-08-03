# Fase 23K-B — Modelo de achados normativos

## Objetivo

Criar o contrato imutável e determinístico usado pelas próximas subfases para
representar achados normativos verificáveis sem executar novas regras elétricas.

A fase estrutura identificadores, estados, severidades, alvos, fontes,
evidências, hipóteses, dependências bloqueantes e revisão humana. Ela não gera
achados automaticamente e não altera cálculos existentes.

## Localização arquitetural

Os modelos ficam em:

```text
src/eletrocopilot/engineering/review/
```

O pacote pertence à camada `engineering` porque futuras revisões relacionarão
resultados do motor, Calculation Ledger, bloqueios, RulesetManifest e
fingerprints. O pacote não depende de Streamlit, Pydantic, infraestrutura,
banco ou IA.

## Estados do achado

O estado técnico pode ser:

- `atendido`;
- `nao_atendido`;
- `pendente`;
- `bloqueado`;
- `nao_aplicavel`.

`atendido` significa apenas que a verificação implementada foi satisfeita no
escopo declarado. Não representa certificação, aprovação profissional ou
conformidade normativa integral.

## Severidade e revisão humana

A severidade é independente do estado técnico:

- `informativa`;
- `baixa`;
- `media`;
- `alta`;
- `bloqueadora`.

O ciclo de revisão humana usa:

- `pending_human_review`;
- `in_review`;
- `human_reviewed`.

Não existem estados como “certificado”, “aprovado pela ABNT” ou “conforme
integralmente”.

## Modelos implementados

- `NormativeFindingTarget` — alvo estável sem reter entidades mutáveis;
- `NormativeSourceReference` — fonte, edição, referência controlada e estado;
- `NormativeEvidence` — evidência de entrada, motor, Ledger, bloqueio, ruleset,
  fingerprint ou relatório;
- `NormativeAssumption` — hipótese explícita que limita a interpretação;
- `BlockingDependency` — dado, fonte, capacidade, parametrização ou revisão
  humana ausente;
- `NormativeFinding` — achado principal, imutável e ordenado.

## Identificadores

Os identificadores são explícitos e estáveis:

```text
FND-*  achados
CAP-*  capacidades
SRC-*  fontes
EVD-*  evidências
ASM-*  hipóteses
DEP-*  dependências
```

O modelo não usa UUID aleatório como identidade determinística do achado.

## Invariantes

- enums devem ser instâncias dos tipos corretos, sem coerção silenciosa;
- textos vazios ou com espaços externos são rejeitados;
- identificadores devem seguir o prefixo e o formato controlados;
- cada achado exige pelo menos uma fonte e uma evidência;
- identificadores duplicados nas coleções são rejeitados;
- fontes, evidências, hipóteses e dependências são convertidas em tuplas e
  ordenadas pelo identificador;
- achado `bloqueado` exige ao menos uma dependência bloqueante;
- achados não bloqueados não podem carregar dependências bloqueantes;
- hashes opcionais de evidência devem ser SHA-256 hexadecimal minúsculo;
- referências normativas armazenam metadados controlados, não texto integral de
  normas licenciadas.

## Escopo preservado

Esta fase não altera:

- regras ou cálculos elétricos;
- política residencial `v0.10`;
- RulesetManifest e fingerprints existentes;
- JSON público `1.0`;
- relatórios, snapshots, CSV ou Streamlit;
- dimensionamento de condutores, proteções, DR, DPS ou queda de tensão;
- dependências do projeto.

## Testes

Os testes unitários cobrem:

- imutabilidade;
- conversão e ordenação determinística de coleções;
- equivalência independente da ordem de entrada;
- identificadores inválidos e duplicados;
- rejeição de strings no lugar de enums;
- regras de dependências bloqueantes;
- obrigatoriedade de fonte e evidência;
- validação de SHA-256;
- rejeição de espaços externos;
- ausência de dependências das camadas externas.

## Próxima fase

A Fase 23K-C deverá usar estes contratos para construir um resultado central de
revisão a partir do projeto, resultados já calculados, Ledgers, bloqueios,
RulesetManifest e fontes controladas. A construção deverá continuar
determinística e não poderá recalcular regras na apresentação.
