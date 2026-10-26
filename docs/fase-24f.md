# Fase 24F — Aplicação controlada da sugestão de balanceamento

## Objetivo

Permitir que uma pessoa aceite, de forma explícita e reversível na sessão, uma
sugestão determinística produzida pela Fase 24E.

A sugestão não se torna uma regra elétrica nem uma nova fonte de verdade. O
plano manual de ligações continua sendo a entrada editável do projeto.

## Fluxo

1. A Fase 24E produz uma proposta a partir do estado reproduzível atual.
2. A interface apresenta as alterações propostas sem mudar o plano.
3. A pessoa seleciona **Aplicar sugestão** e confirma a operação.
4. O motor valida novamente o estado e cria um novo plano completo.
5. A sessão recebe o novo plano; resultados anteriores são invalidados.
6. A pessoa usa **Gerar resultados do projeto** para obter o novo resultado.

Cancelar não altera o plano, os resultados ou o arquivo JSON.

A prévia antes/depois vem da camada técnica e inclui os circuitos fixos.
Ela representa soma de magnitudes estimadas por fase; não substitui o recálculo
normal após aplicar a proposta. A comparação também é apresentada na página
atual de Circuitos e fases, preservando o caminho de compatibilidade da Visão geral.

## Gates obrigatórios

A aplicação depende de duas identidades capturadas na origem da sugestão:

- `source_state_digest`, que identifica o estado reproduzível;
- `source_connection_plan_digest`, que identifica o plano manual.

Se qualquer uma não coincidir com o estado atual, a aplicação é rejeitada com a
mensagem de sugestão desatualizada. A validação também exige que o plano ainda
pertença à divisão de circuitos e ao sistema de alimentação atuais.

Cada associação proposta é conferida antes da criação do novo plano: o circuito
precisa existir, continuar monofásico com neutro e permanecer na fase manual que
deu origem à sugestão. Propostas com circuitos duplicados ou incompatíveis são
rejeitadas.

## Atomicidade e limites

A operação constrói um novo `PlanoLigacoesCircuitos` imutável. Nenhum objeto
de entrada é alterado; se uma validação falhar, nenhum circuito é aplicado.

A 24F altera somente associações monofásicas presentes na proposta. Associações
não propostas, inclusive multifásicas, são preservadas. Ligação trifásica
continua bloqueada no fluxo de cálculo e não é introduzida por esta fase.

A fase não seleciona condutores, disjuntores, DR, DPS, eletrodutos ou queda de
tensão e não declara conformidade com a ABNT NBR 5410.

## Sessão e persistência

Aplicar a proposta muda somente o estado da sessão Streamlit. Não há escrita
automática no JSON. Para manter o novo plano em arquivo, a pessoa deve usar a
exportação JSON normal do aplicativo.

Depois de uma aplicação efetiva, o resultado e a assinatura de entrada
anteriores são removidos da sessão. Não há cálculo de “depois” pela tela nem
reuso de resultado antigo: a geração oficial continua sendo o fluxo normal.

Quando a sugestão não melhora o plano, não existe ação de aplicação.

## Validação

A cobertura inclui:

- aplicação sem mutação do plano de origem;
- validação de `state_digest` e digest do plano;
- rejeição de associação manual alterada;
- idempotência quando não há melhoria;
- preservação da ausência de ação de aplicação quando não há melhoria.

Validação local da fase em 08/09/2026: `uv run pytest` com **1.343 testes
aprovados**. O aviso de cache do Pytest no Windows não afetou os testes.
