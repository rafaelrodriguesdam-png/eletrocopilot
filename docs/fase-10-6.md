# Fase 10.6 - Snapshots e Regressao do Memorial Markdown

## Objetivo

Criar testes de regressao para proteger o contrato textual do memorial Markdown
contra mudancas acidentais em fases futuras.

Esta fase nao implementa PDF, interface Streamlit, IA, banco de dados,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica ou novas regras normativas.

## Estrategia adotada

A estrategia usa um arquivo golden versionado em
`tests/snapshots/initial_memorial_simple.md`.

O teste de integracao renderiza o memorial de um projeto residencial simples e
compara a string Markdown completa com esse arquivo esperado. Essa escolha evita
uma dependencia externa de snapshot testing e mantem o contrato legivel no
repositorio.

## O que o snapshot protege

O snapshot cobre:

- titulo do memorial;
- avisos e responsabilidade tecnica;
- norma base adotada;
- identificacao do projeto;
- ambientes cadastrados;
- cargas cadastradas;
- previsao de carga;
- divisao logica de circuitos;
- corrente por circuito;
- status de condutores bloqueados;
- hipoteses e limitacoes;
- referencias internas;
- registros do Calculation Ledger.

## O que o snapshot nao faz

O snapshot nao substitui:

- testes unitarios dos Value Objects;
- testes unitarios dos algoritmos deterministicos;
- validacao tecnica das regras aplicadas;
- revisao profissional do projeto eletrico;
- governanca de dados normativos oficiais/licenciados.

Ele apenas protege a forma textual esperada do memorial Markdown.

## Como atualizar o snapshot

O snapshot deve ser atualizado apenas quando a mudanca no memorial for
intencional.

Procedimento recomendado:

1. Alterar a renderizacao Markdown ou os dados estruturados do memorial.
2. Rodar os testes e confirmar que a falha de snapshot representa a mudanca
   esperada.
3. Revisar o diff completo do arquivo em `tests/snapshots/`.
4. Confirmar que o novo texto nao afirma conformidade completa com a NBR 5410.
5. Confirmar que o novo texto nao apresenta PDF, IA, banco, interface,
   disjuntores ou queda de tensao como funcionalidades implementadas.
6. Atualizar o snapshot de forma explicita e revisar novamente o diff antes do
   commit.

Nao se deve atualizar snapshot apenas para "fazer o teste passar". O diff e
parte da revisao tecnica.

## Garantias adicionadas

Os testes verificam que:

- o Markdown renderizado e exatamente igual ao snapshot;
- o snapshot contem secoes e termos tecnicos essenciais;
- o snapshot nao contem afirmacoes perigosas de conformidade completa;
- o snapshot nao declara geracao de PDF como funcionalidade implementada.

## Limitacoes

- O snapshot cobre um projeto residencial simples, nao todos os cenarios.
- Mudancas legitimas em formatacao exigirao revisao e atualizacao manual do
  arquivo golden.
- O snapshot protege texto, nao calcula novamente regras de engenharia.

## Proxima etapa recomendada

A proxima etapa deve permanecer fora de PDF e interface ate que o time escolha
se quer avancar para protecoes, para uma preparacao adicional do contrato de
relatorio ou para parametrizacao normativa pendente.
