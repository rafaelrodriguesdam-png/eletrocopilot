# Fase 24UX-4 - ADR da decisao de frontend

## Objetivo

Formalizar a decisao arquitetural resultante das Fases 24UX-0 a 24UX-3,
sem realizar nova migracao ou alteracao funcional da interface.

## Evidencias consideradas

A decisao utiliza como base:

- o baseline de UX e arquitetura da 24UX-0;
- a decomposicao inicial de estado da 24UX-1a;
- o Streamlit multipagina funcional da 24UX-1b;
- a validacao mensuravel e o gate da 24UX-2;
- o spike controlado NiceGUI da 24UX-3.

A 24UX-2 registrou melhoria material da reorganizacao Streamlit e observou,
no ensaio humano interno do Fluxo A, reducao aproximada de 40 para 20 segundos.

A 24UX-3 confirmou que NiceGUI e tecnicamente viavel e pode reutilizar o
motor deterministico, mas evidenciou custo adicional de dependencia,
operacao, testes e acabamento de interface.

## Decisao

A decisao formal foi registrada na ADR 0010:

**manter o Streamlit multipagina como frontend atual do EletroCopilot.**

NiceGUI nao foi rejeitado. Ele permanece como alternativa futura tecnicamente
viavel.

Nao sera realizada migracao ampla de frontend nesta etapa.

## Reavaliacao futura

A ADR 0010 registra gatilhos objetivos para reabrir a decisao caso requisitos
de UX, interacao, estado, autenticacao, escala, deploy ou manutencao mudem de
forma material.

Assim, a decisao nao significa manter Streamlit indefinidamente.

## Relacao com a ADR 0001

A ADR 0001 permanece como registro historico da escolha inicial da interface
local do MVP.

A ADR 0010 atualiza essa escolha para o contexto atual de interface multipagina
e beta publica, preservando a regra de desacoplamento entre frontend e motor.

## Escopo

Esta fase e documental.

Nao altera:

- codigo de producao;
- motor de engenharia;
- calculos;
- regras normativas;
- JSON ou persistencia;
- Streamlit ou NiceGUI em runtime;
- deploy da beta.

## Resultado

A escolha arquitetural deixa de permanecer aberta durante a evolucao funcional.

O Streamlit multipagina segue como frontend atual e a eventual troca deve ser
motivada por novos requisitos ou evidencias.

## Proxima etapa

A proxima etapa planejada e a Fase 24UX-5, responsavel pela consolidacao da
alternativa escolhida antes da retomada da Fase 24E.
