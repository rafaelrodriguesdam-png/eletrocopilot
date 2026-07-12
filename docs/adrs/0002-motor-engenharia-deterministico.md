# ADR 0002 - Manter motor de engenharia deterministico

Status: Aceita

Data: 2026-07-12

## Contexto

Projetos eletricos exigem calculos rastreaveis, revisaveis e reproduziveis. O
uso de IA para calcular diretamente poderia gerar resultados nao deterministas
ou sem justificativa tecnica verificavel.

## Decisao

Manter todos os calculos de engenharia em algoritmos deterministicos em Python,
com testes automatizados e registros no Calculation Ledger quando aplicavel.

## Consequencias positivas

- Melhora rastreabilidade e repetibilidade dos resultados.
- Reduz risco tecnico em decisoes de engenharia.
- Facilita testes unitarios, integracao e revisao por professor/profissional.
- Mantem a IA futura restrita a interpretar, organizar e explicar.

## Consequencias negativas e limites

- Exige parametrizacao explicita de regras e dados tecnicos.
- A evolucao de novas regras e mais lenta que uma resposta livre de IA.
- O sistema nao deve inventar valores quando faltar dado normativo.

## Observacoes

IA futura podera apoiar linguagem natural e explicacao de resultados, mas nao
podera substituir o motor deterministico nem tomar decisoes de engenharia.
