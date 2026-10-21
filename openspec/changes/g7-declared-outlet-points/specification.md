# Especificação proposta

Estado: contrato aprovado pelo usuário em 20/10/2026; correção da PR #52
incorporada à branch da PR #51 por fast-forward autorizado, no head `6310ba52`.
CI #168 aprovada com 1.432 testes. Aceite acadêmico funcional registrado pelo
usuário; parecer profissional pendente, sem bloquear a continuidade acadêmica.
A decisão de fluxo não altera R1–R10 ou os critérios de aceitação.

## Entradas e compatibilidade

R1. `quantidade_pontos_tug_prevista`: inteiro positivo opcional por ambiente.
Representa o TOTAL de pontos físicos previstos, incluindo os mínimos; não é
número de módulos nem número de pontos adicionais. Rejeitar booleanos,
fracionários e valores fora do limite computacional já adotado para quantidades.

R2. Sem valor declarado, o projeto permanece em modo estimado para esse ambiente,
usando o mínimo e mostrando essa origem no resultado, Ledger e relatório.
Importar arquivo antigo não constitui declaração de uma quantidade real.

R3. Com valor declarado, o motor valida que o total não é inferior ao mínimo
aplicável. A UI não implementa a regra elétrica: recebe a validação do motor.
Rejeitar o cálculo sem apagar o valor informado se houver insuficiência.

R4. `justificativa_analogia`: texto opcional de até 500 caracteres, preservado
no JSON e apresentado no Ledger/relatório. Para ambiente
`ANALOGO_COZINHA_SERVICO`, exigir texto não vazio após normalização de espaços
antes de calcular. Não preencher a justificativa automaticamente na migração.

## Contagem e potência

R5. O conjunto abrangido usa a quantidade efetiva de cada ambiente: declarada,
se informada; mínima estimada, caso contrário. O Ledger deve distinguir as duas
origens e informar se o total abrangido contém alguma estimativa.

R6. A potência de TUG usa a mesma quantidade efetiva para calcular todos os pontos
do ambiente e a mesma política alternativa já existente. O circuito consome
esse resultado pronto. Não somar novamente a potência de pontos já incluídos.

R7. Cozinha integrada é um único registro de ambiente: não desmembrar
automaticamente nem somar o mesmo registro duas vezes. A modelagem de recintos
e seu perímetro continuam responsabilidade de quem cadastra o projeto.

R8. Não interpretar `Carga.quantidade` de TUG histórica como quantidade de pontos.
Na proposta, a presença simultânea de total explícito e cargas TUG declaradas no
mesmo ambiente bloqueia o cálculo com instrução de reconciliação manual.
O importador preserva as entradas e não as remove, converte ou reduz por conta
própria. Sem total explícito, o legado permanece identificado como estimado,
sem alegação de que sua contagem corresponde ao total físico previsto.

## Estados e persistência

R9. JSON 1.4 exporta somente entradas. Migração 1.3 para 1.4 adiciona campos nulos,
sem inventar totais ou justificativas. Manter a cadeia de migração e os schemas
1.0 a 1.3. Não alterar silenciosamente o significado de `Carga.quantidade`.

R10. Ambos os campos participam das identidades pertinentes. Alterá-los invalida
resultados, plano de ligações quando sua divisão muda e sugestões de fases.
Não reutilizar Ledger ou relatórios produzidos antes da alteração.

## Critérios de aceitação

- [x] Cozinha com 3 pontos + 3 banheiros com 1 cada: total 6 e cozinha 1.800 VA.
- [x] Declarar 4 pontos na cozinha do caso anterior: total 7 e cozinha 1.400 VA;
  a quarta tomada não é somada novamente como carga adicional do circuito.
- [x] Cozinha com 3 pontos + 4 banheiros com 1 cada: total 7 e cozinha 1.300 VA.
- [x] Acrescentar pontos na sala não altera o total do grupo abrangido.
- [x] Mudança de 7 para 6 pontos restaura o critério padrão e invalida resultados.
- [x] Total inferior ao mínimo é rejeitado sem perda de entradas.
- [x] Total explícito com TUG histórica ambígua é bloqueado para reconciliação.
- [x] Analogia vazia/composta só por espaços impede cálculo; texto válido aparece
  no Ledger e relatório e sobrevive ao ciclo de exportação/importação.
- [x] Arquivo antigo conserva todas as cargas e apresenta origem estimada e
  justificativa ausente como pendências, sem aprovação implícita.
- [x] Alterações de cada campo invalidam assinatura/fingerprint e saídas antigas.

Os valores esperados acima testam a política proposta para implementação; não
substituem a conferência e aceitação do contrato pelo responsável pela revisão.

## Decisão de continuidade acadêmica — 20/10/2026

Por decisão expressa do usuário, o parecer profissional permanece pendente para
eventual uso profissional, sem bloquear o desenvolvimento do protótipo acadêmico.
O aceite acadêmico não aprova a revisão normativa nem declara conformidade integral.
Os bloqueios do motor, as fontes pendentes e as limitações permanecem vigentes.
Publicação e integração em `main` exigem autorização específica.
