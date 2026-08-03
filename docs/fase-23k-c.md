# Fase 23K-C — Caso de uso central de revisão

## Objetivo

Construir uma revisão normativa determinística e imutável a partir das saídas
já calculadas pelo motor. A fase não executa novos cálculos elétricos e não
depende de Streamlit, infraestrutura, banco de dados ou IA.

## Entradas

O caso de uso recebe:

- pacote consolidado preliminar;
- fingerprint do cálculo;
- RulesetManifest;
- fontes normativas controladas.

Antes de gerar achados, ele confirma a concordância entre projeto, previsão,
circuitos, correntes, preparações, bloqueios, materiais, relatório,
fingerprint e ruleset.

## Resultado

`ResidentialProjectReview` contém somente:

- versão do contrato de revisão;
- identificação técnica estável do projeto;
- nome para exibição;
- RulesetManifest;
- fingerprint;
- fontes controladas;
- achados ordenados deterministicamente.

Datas de geração, UUIDs dos Ledgers, objetos de sessão, Markdown renderizado e
entidades mutáveis não entram na identidade do resultado.

## Achados iniciais

A revisão produz:

- segregação preliminar entre TUG gerais e cozinha/serviço;
- pendência da divisão executiva final de circuitos;
- rastreabilidade da origem da tensão;
- um achado de condutor por circuito;
- estado de revisão do ruleset.

`atendido` significa somente que a verificação implementada passou dentro do
escopo declarado. Não representa certificação, aprovação profissional ou
conformidade normativa integral.

## Inconsistências estruturais

Divergências entre coleções, projetos, versões, fingerprint e ruleset interrompem
a construção da revisão com erro explícito.

Uma falha técnica verificável, como mistura indevida de grupos TUG, não gera
exceção: ela produz um achado `nao_atendido`.

## Escopo preservado

Esta fase não altera:

- cálculos e regras elétricas;
- política residencial `v0.10`;
- RulesetManifest e fingerprints existentes;
- JSON público `1.0`;
- relatórios, snapshots, CSV e Streamlit;
- condutores finais, disjuntores, DR, DPS ou queda de tensão.

## Próxima fase

A Fase 23K-D criará DTOs somente leitura, presenter e tela “Revisar projeto”,
consumindo o resultado desta fase sem recalcular regras na interface.
