# Fase 10 - Memorial de Calculo Inicial

## Objetivo

Criar um memorial de calculo inicial, estruturado e rastreavel, usando apenas os
dados e resultados que o sistema ja produz.

Esta fase nao implementa PDF, interface Streamlit, IA, banco de dados,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica ou novas regras normativas.

## Decisao arquitetural

O memorial foi dividido em duas partes:

- estrutura de dados em `engineering/memorial/initial.py`;
- renderizacao Markdown em `infrastructure/reports/markdown.py`.

Essa separacao impede que o dominio ou o motor de engenharia dependam de
Markdown. O memorial estruturado pode, futuramente, alimentar PDF, interface ou
outros formatos sem mudar os calculos.

## Estrutura do memorial

O memorial inicial contem:

- identificacao do projeto;
- aviso de copiloto tecnico;
- norma base adotada;
- aviso sobre dados normativos protegidos;
- limitacoes do MVP;
- ambientes cadastrados;
- cargas cadastradas;
- previsao de iluminacao;
- previsao de TUG;
- cargas especificas e TUE;
- divisao logica de circuitos;
- corrente por circuito;
- criterios de instalacao de condutores;
- status do dimensionamento de condutores;
- bloqueios por ausencia de dados oficiais/licenciados;
- referencias internas;
- hipoteses e limitacoes;
- registros do Calculation Ledger.

## Fonte de rastreabilidade

O memorial consome os ledgers ja gerados pelas fases anteriores. Ele nao inventa
formulas, justificativas ou regras paralelas. A renderizacao textual apenas
organiza os passos registrados em `CalculationLedger`.

## Condutores

Condutores continuam bloqueados sem dados oficiais/licenciados parametrizados e
auditados. O memorial registra esse bloqueio como status tecnico, incluindo a
mensagem retornada pelo motor.

## Saida Markdown

A Fase 10 inclui uma renderizacao Markdown em camada de infraestrutura. Essa
saida e texto estruturado em memoria; nenhum arquivo PDF e gerado.

## Revisao posterior

A Fase 10.5 revisa esta saida Markdown como contrato textual para futuras
camadas de PDF e interface. O memorial estruturado continua independente de
Markdown, e a renderizacao continua sem criar arquivos ou novas regras de
engenharia.

## Limitacoes

- A NBR 5410 completa nao esta implementada.
- O sistema nao substitui validacao profissional.
- Dados normativos protegidos nao sao copiados no codigo.
- Disjuntores ainda nao foram implementados.
- Queda de tensao ainda nao foi implementada.
- Nao ha PDF, IA, banco de dados ou interface nesta fase.

## Testes

Foram adicionados testes para:

- geracao de memorial com projeto simples;
- memorial contendo ambientes;
- memorial contendo iluminacao e TUG;
- memorial contendo TUE;
- memorial contendo circuitos;
- memorial contendo corrente por circuito;
- memorial indicando bloqueio de condutores sem dados oficiais;
- memorial contendo limitacoes do MVP;
- uso do Calculation Ledger como rastreabilidade;
- garantia de que PDF, IA, interface, banco, disjuntores e queda de tensao nao
  foram implementados.

## Proxima etapa recomendada

A proxima etapa recomendada e revisar o memorial inicial como contrato de
relatorio textual e, somente depois, planejar uma fase futura de exportacao.
PDF, interface e novos calculos devem permanecer separados.
