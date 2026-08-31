# Fase 24UX-3 - spike controlado NiceGUI

## Objetivo

A Fase 24UX-3 realizou um spike pequeno, reversivel e comparavel com NiceGUI.
O objetivo nao era migrar a aplicacao, mas verificar se outro frontend poderia
reaproveitar o motor atual sem duplicar regras eletricas.

## Escopo executado

O experimento reproduziu apenas o Fluxo A:

1. carregar o mesmo exemplo residencial utilizado pelo Streamlit;
2. apresentar o resumo do projeto;
3. executar o fluxo deterministico existente;
4. apresentar a potencia prevista;
5. apresentar a quantidade de circuitos;
6. indicar o proximo passo.

Nao houve port completo da aplicacao.

## Reaproveitamento do motor

A auditoria confirmou que presentation/streamlit/flow.py nao possui import
direto de Streamlit nem NiceGUI.

O spike reutilizou o mesmo demo, o mesmo fluxo deterministico, as assinaturas
de entrada, os resumos e os formatadores existentes.

A interface NiceGUI nao implementou calculos de engenharia e nao importou
engineering diretamente.

## Evidencias tecnicas

Durante o experimento foram aprovados:

- smoke do Streamlit existente;
- smoke do fluxo compartilhado;
- import do NiceGUI;
- Black;
- Ruff;
- MyPy;
- testes selecionados do Streamlit;
- quatro testes dedicados ao Fluxo A;
- git diff --check.

Os quatro testes do spike validaram estado inicial, carregamento do mesmo demo,
geracao pelo fluxo existente e descarte dos resultados derivados ao recarregar
o exemplo.

## Custo observado

A instalacao de NiceGUI 3.16.0 adicionou 27 pacotes ao ambiente e aproximadamente
767 linhas ao lockfile experimental.

O primeiro prototipo funcionou, mas apresentou baixo aproveitamento visual e
aparencia generica.

Um segundo layout demonstrou maior liberdade de design, mas tambem exigiu
consideravelmente mais codigo de apresentacao e acabamento.

Durante o redesign foi identificada uma particularidade do ciclo de vida do
NiceGUI: ui.add_css no escopo global, combinado com @ui.page, provocou erro
no startup real do servidor.

Black, Ruff, MyPy e os testes unitarios nao detectaram essa falha. Uma eventual
adocao do framework deveria incluir smoke de startup real.

## Comparacao com Streamlit

A Fase 24UX-2 ja havia demonstrado melhoria material com a reorganizacao
multipagina do Streamlit.

No ensaio humano interno do Fluxo A, o tempo observado caiu de aproximadamente
40 segundos na interface legada para 20 segundos na interface multipagina.

Portanto, o projeto ja possui uma interface funcional com melhoria mensuravel,
enquanto o produto ainda passa por forte evolucao funcional.

## Conclusao

NiceGUI foi considerado tecnicamente viavel.

O experimento comprovou que o motor existente pode ser reaproveitado e que uma
interface mais customizada pode ser construida sem duplicar regras eletricas.

Entretanto, a migracao neste momento aumentaria dependencia, complexidade
operacional, superficie de testes e trabalho de design sem beneficio suficiente
para justificar a troca do frontend atual.

NiceGUI nao foi rejeitado.

A reavaliacao de frontend deve ocorrer futuramente, quando o produto estiver
mais completo e os requisitos reais de interface estiverem mais maduros.

## Recomendacao para a 24UX-4

**Manter o Streamlit multipagina como frontend oficial no estado atual e adiar
uma nova avaliacao de frontend para uma etapa posterior de maturidade do
produto.**

A decisao arquitetural formal permanece reservada para a ADR da Fase 24UX-4.

## Estado do spike apos a avaliacao

O codigo experimental, os testes especificos e a dependencia NiceGUI foram
removidos antes do fechamento da fase.

pyproject.toml e uv.lock retornaram ao estado original.

Assim, apenas as evidencias e conclusoes documentais do experimento devem
seguir para a main.

## Invariantes preservados

- nenhuma regra eletrica foi transferida para presentation;
- nenhuma nova regra normativa foi criada;
- JSON continua persistindo somente entradas;
- resultados derivados nao foram adicionados a persistencia;
- resultados stale continuam explicitos;
- nao foi criada recomendacao automatica de fase;
- nao houve alegacao de conformidade completa com a NBR 5410;
- a evolucao funcional planejada para a Fase 24E nao foi antecipada.

## Proxima etapa

A proxima etapa e a Fase 24UX-4, responsavel por registrar em ADR a decisao
arquitetural resultante da comparacao.
