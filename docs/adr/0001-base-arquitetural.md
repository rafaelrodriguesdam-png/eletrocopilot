# ADR 0001: Base Arquitetural

## Status

Aceita.

## Contexto

O EletroCopilot precisa apoiar projetos eletricos residenciais sem permitir que
a IA tome decisoes de engenharia. Calculos devem ser deterministicos,
testaveis e rastreaveis.

## Decisao

Adotar Clean Architecture com Domain-Driven Design leve, Ports and Adapters e
regras normativas versionadas.

## Consequencias

- A interface nao chama calculos diretamente.
- A IA nao acessa o motor de engenharia.
- O dominio permanece independente de frameworks.
- Cada calculo futuro devera registrar entradas, hipoteses, regra aplicada e
  resultado.
