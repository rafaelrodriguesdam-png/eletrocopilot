# Fase 24D-4 — Apresentação do balanceamento manual de fases

Esta subfase integra à interface Streamlit a leitura descritiva das correntes
por fase e das métricas já calculadas pelas Fases 24D-1, 24D-2 e 24D-3.

A interface continua exigindo decisão manual do usuário sobre a ligação de
cada circuito. Nenhuma fase é selecionada, recomendada ou balanceada
automaticamente.

## Fluxo apresentado

Depois de existir um plano manual de ligações válido, a interface apresenta:

- corrente calculada para cada fase disponível;
- corrente mínima;
- corrente máxima;
- amplitude absoluta entre as correntes de fase;
- fases empatadas na menor corrente;
- fases empatadas na maior corrente;
- diferenças absolutas entre pares de fases;
- circuitos ainda sem ligação manual;
- digest do estado técnico reproduzível em área de rastreabilidade.

Os valores apresentados são derivados do mesmo fluxo reproduzível da Fase
24D-3.

## Alteração manual

O usuário continua escolhendo explicitamente a ligação de cada circuito.

Ao alterar, por exemplo, um circuito de `F2 + N` para `F1 + N` e salvar o novo
plano:

1. o plano manual é reconstruído;
2. o estado reproduzível correspondente é atualizado;
3. as correntes conforme ligação são recalculadas pelo motor existente;
4. a agregação por fase é reconstruída;
5. as métricas descritivas são reconstruídas;
6. a interface apenas apresenta o novo resultado.

A aplicação não escolhe qual alteração deve ser feita.

## Separação arquitetural

A regra elétrica permanece fora da camada Streamlit.

A subfase introduz um presenter somente leitura para converter os resultados
técnicos em dados adequados à apresentação.

A orquestração da interface consome o fluxo reproduzível já implementado e
reaproveita as correntes produzidas nesse fluxo, evitando um segundo cálculo
redundante apenas para preencher a tabela histórica de apresentação.

## Planos parciais

Planos parciais continuam válidos.

Circuitos mantidos como `Não definida`:

- não recebem fase automaticamente;
- não recebem corrente automaticamente;
- permanecem explicitamente listados como pendentes;
- continuam presentes nas métricas como pendências do plano.

## Limites deliberados

A leitura desta fase é descritiva e não normativa.

A interface não:

- calcula percentual normativo de desequilíbrio;
- define limite máximo aceitável;
- classifica o balanceamento como bom, ruim, adequado ou inadequado;
- recomenda fase;
- sugere movimento de circuito;
- executa balanceamento automático;
- seleciona condutores;
- seleciona proteção;
- calcula queda de tensão;
- altera o schema JSON;
- persiste métricas derivadas.

A sugestão automática determinística permanece reservada para a Fase 24E.

## Rastreabilidade

O digest exibido identifica o estado técnico reproduzível associado ao plano
manual utilizado no cálculo.

Ele não representa:

- certificação;
- aprovação profissional;
- conformidade normativa integral;
- avaliação da qualidade do balanceamento.

## Testes

A subfase possui regressões para:

- orquestração do fluxo reproduzível até as métricas;
- presenter somente leitura;
- preservação de circuitos pendentes;
- representação de empates;
- mudança manual entre fases;
- atualização dos extremos após mudança do plano;
- ausência de recomendação automática;
- integração com a interface real via Streamlit AppTest;
- preservação da apresentação anterior de corrente conforme ligação.

## Verificação visual manual

Foi realizada verificação manual no Streamlit com o exemplo residencial.

Com um circuito explicitamente ligado em `F2 + N`, a tela apresentou:

- F1 sem corrente associada ao circuito;
- F2 com a corrente calculada;
- F1 como fase de menor corrente;
- F2 como fase de maior corrente;
- amplitude correspondente à diferença entre as fases;
- circuitos ainda sem ligação;
- diferenças absolutas entre fases;
- rastreabilidade separada em área expansível.

A interface permaneceu descritiva, sem sugerir automaticamente uma nova fase.

## Feedback de experiência

A validação manual também confirmou um problema mais amplo de experiência do
usuário: a interface atual concentra muitas informações, possui páginas
verticais extensas e mistura ações principais com informações técnicas e de
auditoria.

Esse problema não é corrigido nesta subfase para evitar expansão indevida de
escopo.

Uma reavaliação dedicada da arquitetura de informação e do frontend deverá ser
tratada separadamente após o encerramento da Fase 24D e antes de novas
funcionalidades que dependam fortemente da experiência de interação.

Essa futura avaliação deverá comparar, com critérios objetivos de UX e
manutenção, pelo menos a reorganização multipágina do Streamlit atual e uma
alternativa Python-first de frontend, sem pressupor antecipadamente qual
tecnologia será escolhida.

## Evolução

Após a 24D-4 permanece a **24D-5**, dedicada às regressões finais, consistência
documental e encerramento da Fase 24D.

A Fase 24E continua reservada para sugestão automática determinística de
balanceamento.
