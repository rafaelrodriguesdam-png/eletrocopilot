# Fase 12.9 - Ensaio Final / QA da Apresentacao Local

## Objetivo

Esta fase prepara o EletroCopilot para uma apresentacao academica local,
revisando os documentos de demonstracao e criando um checklist final de ensaio.

Nao foram criadas novas funcionalidades, regras normativas ou calculos de
engenharia.

## Escopo realizado

- Revisao dos documentos de execucao local e apresentacao.
- Criacao de um checklist final de ensaio.
- Reforco de que o Streamlit roda localmente.
- Reforco de que `http://127.0.0.1:8501` funciona apenas no computador que
  executa o servidor.
- Reforco de que GitHub privado guarda o codigo, mas nao publica a interface
  como site online.
- Registro de que a apresentacao deve explicar condutores pendentes,
  limitacoes do MVP e proximas fases.

## Checklist de ensaio

O checklist principal desta fase esta em `docs/checklist-ensaio-final.md`.

Ele orienta o apresentador a:

- abrir o PowerShell;
- entrar na pasta do projeto;
- rodar os testes;
- iniciar o Streamlit;
- abrir a interface local;
- carregar o exemplo residencial;
- gerar resultados;
- conferir as abas principais;
- explicar limitacoes e bloqueios;
- encerrar o servidor com `Ctrl+C`.

## Pontos de fala revisados

Durante a apresentacao, a explicacao deve deixar claro:

- o EletroCopilot e um copiloto tecnico para projetos eletricos residenciais;
- o sistema nao substitui validacao profissional;
- a IA nao executa calculos de engenharia;
- o motor deterministico em Python e responsavel pelos calculos;
- o Calculation Ledger registra rastreabilidade;
- condutores seguem bloqueados sem dados oficiais/licenciados parametrizados;
- disjuntores e queda de tensao ainda nao foram implementados;
- PDF, banco, login e deploy online ainda nao existem.

## Limitacoes preservadas

Esta fase nao implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticacao ou SaaS;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas.

## Resultado esperado

Ao final desta fase, o projeto deve estar pronto para uma demonstracao local
controlada, com documentacao suficiente para professor, colegas e integrantes do
grupo entenderem como rodar, apresentar e explicar o MVP sem confundir a entrega
local com um produto online ou profissional completo.

## Proxima recomendacao

Apos o commit desta fase, a recomendacao e congelar a branch de apresentacao ou
abrir uma fase separada apenas se houver necessidade de ajustes pequenos apos
feedback do professor. Qualquer evolucao tecnica, como PDF, protecoes, queda de
tensao, banco ou IA, deve continuar exigindo aprovacao explicita e fase propria.
