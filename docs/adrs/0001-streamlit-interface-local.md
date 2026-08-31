# ADR 0001 - Usar Streamlit como interface local do MVP

> **Status de exposição:** parcialmente superado. A decisão de manter a
> interface desacoplada do motor permanece válida, mas a afirmação histórica de
> ausência de deploy público deixou de representar o estado após a publicação da
> beta pública.
>
> **Atualização arquitetural:** a ADR 0010 mantém o Streamlit multipágina como
> frontend atual após a comparação da Fase 24UX e define gatilhos explícitos para
> futura reavaliação.


Status: Aceita

Data: 2026-07-12

## Contexto

O MVP precisava de uma interface simples para demonstrar o fluxo residencial do
EletroCopilot sem exigir backend web, autenticacao, deploy ou banco de dados.

## Decisao

Usar Streamlit como interface local do MVP, mantendo a regra de que a interface
apenas coleta entradas, chama o fluxo existente e exibe resultados.

## Consequencias positivas

- Permite demonstracao rapida em ambiente academico local.
- Reduz complexidade inicial de frontend e backend.
- Facilita testes de funcoes auxiliares fora da execucao visual.
- Permite evoluir o motor sem acopla-lo a uma interface especifica.

## Consequencias negativas e limites

- Nao representa deploy publico nem SaaS.
- Nao substitui uma interface web completa para uso profissional.
- O estado local do Streamlit e temporario.
- A interface nao deve conter regra de calculo eletrico.

## Observacoes

Uma interface futura, como web app, API ou aplicativo desktop, podera consumir o
mesmo motor deterministico desde que respeite as fronteiras arquiteturais.
