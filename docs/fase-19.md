# Fase 19 - Refinamento do relatório Markdown

## Objetivo

Refinar a qualidade textual, estrutural e visual dos documentos Markdown já
existentes no EletroCopilot:

- memorial descritivo e de cálculo preliminar;
- levantamento preliminar de pontos, cargas e circuitos;
- relatório preliminar consolidado.

A fase não implementa PDF, não altera cálculos elétricos, não altera regras
normativas, não muda o schema JSON e não modifica o motor de engenharia.

## Decisões tomadas

- O relatório consolidado deixou de colar memorial e levantamento inteiros em
  sequência.
- O relatório consolidado passou a ter seções numeradas, resumo executivo,
  limitações concentradas e apêndice de rastreabilidade.
- O aviso geral completo sobre validação profissional e implementação parcial da
  NBR 5410 fica centralizado uma vez no relatório consolidado; status individuais
  por circuito não são tratados como repetição indevida.
- O antigo título público `Lista de Materiais Inicial` foi substituído por
  `Levantamento preliminar de pontos, cargas e circuitos`.
- Circuitos passaram a ser descritos como organização elétrica lógica, e não
  como materiais físicos de compra.
- Materiais físicos podem ser mencionados como não quantificados, mas nunca
  recebem quantidade final inventada.
- Identificadores `ECOP-*` e detalhes do Calculation Ledger foram concentrados
  no apêndice.
- Condutores bloqueados passaram a ser apresentados como
  `Seção do condutor: não dimensionada`, sem concatenar `mm2` a valor
  inexistente.
- Datas de geração no relatório consolidado são exibidas em formato brasileiro,
  usando a data recebida pelo pacote.
- Quantidades usam singular e plural explícitos para termos como ponto,
  ambiente, circuito, carga específica e TUE.

## O que foi preservado

- valores de potência;
- valores de corrente;
- divisão lógica de circuitos;
- previsão de iluminação, TUG e TUE;
- bloqueio de condutores sem dados oficiais/licenciados;
- Calculation Ledger;
- referências internas;
- snapshots de regressão;
- bloqueio de documentos antigos quando resultados ficam desatualizados na
  interface.

## Limitações

- O relatório continua preliminar.
- O sistema não afirma conformidade completa com a NBR 5410.
- O relatório não representa projeto executivo pronto.
- Cabos, disjuntores, DR, DPS, eletrodutos e queda de tensão continuam fora do
  escopo.
- PDF não foi implementado.
- A formatação brasileira foi aplicada apenas em documentos destinados ao
  usuário; dados técnicos exportáveis por máquina não foram alterados.

## Testes

Foram ampliados testes de:

- formatação brasileira de datas e números;
- pluralização;
- unidade inexistente sem sufixo solto;
- estrutura do relatório consolidado;
- ECOP-* no apêndice;
- ledger sem duplicação integral no corpo principal;
- preservação de potência e corrente;
- bloqueio das saídas antigas na interface quando os dados ficam
  desatualizados.

## Critério de conclusão

A fase é considerada concluída quando:

- renderizadores Markdown passam nos testes focados;
- snapshots são atualizados intencionalmente;
- suíte completa passa;
- MkDocs build passa em modo estrito;
- QA manual confirma acentuação, data brasileira, plurais, ausência do texto
  antigo `Não calculada nesta fase mm2` e documentos bloqueados quando
  desatualizados.
