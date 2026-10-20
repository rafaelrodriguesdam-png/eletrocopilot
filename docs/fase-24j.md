# Fase 24J — Regras mínimas de TUG

## Objetivo

Implementar o critério de potência alternativa da previsão residencial de TUG
na cláusula 9.5.2.2.2 da ABNT NBR 5410:2004, versão corrigida 2008, e registrar
com precisão o limite da modelagem da quantidade citada na cláusula 9.5.2.2.1.

## Decisões de cálculo

- A quantidade mínima de pontos é calculada pelo critério atual de perímetro.
  Quando o projetista declara um total previsto válido, ele substitui a
  estimativa na contagem e na atribuição de potência.
  A exigência de duas tomadas de corrente sobre a bancada não vira um piso de
  dois pontos: a norma permite que as tomadas estejam no mesmo ponto ou em
  pontos distintos, e o modelo não representa tomadas individuais ou geometria.
- No projeto, somam-se as quantidades efetivas, declaradas ou estimadas, dos
  ambientes atendidos pelo critério de
  potência maior. Até seis pontos, inclusive, os três primeiros recebem a
  potência maior. Acima de seis pontos no conjunto, passam a ser considerados
  dois primeiros pontos por ambiente. A potência restante permanece calculada
  pela política vigente.
- O Ledger registra o total de pontos abrangidos, o limite usado e se o critério
  alternativo foi aplicado.

## Limites

A classificação de ambientes análogos segue manual. O motor não verifica
geometria, posicionamento, uniformidade ou a existência de bancada. O
responsável pelo projeto deve confirmar os pontos na planta. Outras exigências,
como circuitos, proteção, condutores e queda de tensão, seguem parciais ou fora
do escopo. Esta fase não declara conformidade integral com a NBR 5410.

## Validação

Os testes de regressão incluem cozinha com três pontos e três ou quatro
banheiros de um ponto cada: o total abrangido passa de seis para sete.
Uma sala com três pontos acompanha ambos os casos para verificar sua exclusão
desse total. São conferidos a potência da cozinha, os valores dos banheiros,
o critério registrado no Ledger e a potência efetivamente usada nos circuitos.
Esses testes verificam a política implementada; não substituem o parecer
normativo qualificado ainda pendente no PR #51.

Foram adicionados testes para o limiar de seis pontos, o critério acima do
limiar, o Ledger e a previsão usada pela divisão de circuitos. A CI e a suíte
completa devem passar no head final da branch antes da revisão e do merge.

## Correção aprovada de pontos previstos e analogia

O contrato OpenSpec `g7-declared-outlet-points` foi aprovado pelo usuário em
20/10/2026 para implementação. A correção adiciona total previsto de pontos por
ambiente, justificativa de analogia e persistência JSON 1.4. A política interna
passa para v0.13 e usa a quantidade efetiva declarada, ou a mínima estimada
explicitamente identificada quando não houver declaração.

O total declarado inclui os pontos mínimos. Não é o número de adicionais,
nem de módulos ou unidades de carga. O motor impede total inferior ao mínimo,
analogia sem justificativa e total explícito coexistindo com TUG legada ambígua
no mesmo ambiente. A migração preserva entradas e exige reconciliação manual,
sem inventar a quantidade física a partir de `Carga.quantidade`.

Caso de regressão: cozinha com quatro pontos declarados e três banheiros de
um ponto resulta em sete pontos abrangidos e 1.400 VA de TUG na cozinha,
consumidos uma única vez pelo circuito. Com três pontos na cozinha, o total
volta a seis e a cozinha recebe 1.800 VA. Os pontos da sala ficam fora dessa soma.

A alternativa acima de seis pontos é aplicada automaticamente por escolha da
política do MVP, sem seletor entre critérios. A saída documental informa essa
escolha, as origens estimadas e a justificativa de analogia. Nenhum cálculo de
demanda, condutor, proteção ou posição física é introduzido por esta correção.
A aprovação do contrato de implementação não é aprovação profissional final da G7.
