# Especificação — EC-08

- R1: antes de substituir trabalho existente, exigir confirmação explícita e
  informar que o carregamento substitui entradas e descarta resultados atuais.
  Trabalho existente inclui ambientes/cargas, alimentação, plano/resultados e
  dados gerais ou critérios de condutor diferentes dos padrões iniciais. Não
  considerar sessão vazia apenas porque não há ambientes.
- R2: validar tamanho, conteúdo e schema antes de apresentar confirmação.
  Arquivo inválido ou excessivo não cria autorização pendente nem altera dados.
- R3: enquanto aguarda confirmação e ao cancelar, preservar projeto, resultados,
  assinatura, plano e editores. Cancelar limpa somente o estado transitório da
  importação; não remove ambientes nem zera a sessão.
- R4: vincular a confirmação aos bytes do arquivo e ao estado atual relevante.
  Trocar/remover arquivo, mudar projeto/plano ou iniciar outra substituição
  invalida a autorização anterior. Um rerun não confirma nem aplica importação.
  Não reaproveitar checkbox/booleano global de confirmação entre arquivos.
- R5: oferecer download do JSON atual antes da substituição usando o exportador
  existente. Informar o alcance do backup. Download não confirma a importação;
  falha de exportação apresenta erro seguro e preserva o estado.
- R6: confirmar agenda uma única aplicação pelo mecanismo existente, carrega
  entradas/plano conforme o bundle e limpa os resultados derivados como hoje.
  A confirmação repetida ou rerun não reaplica dados antigos.
- R7: sessão inicial sem trabalho mantém importação simples. Edição não salva
  deve bloquear substituição até salvar/cancelar a edição, reutilizando os
  controles de edição existentes e sem descartar o rascunho.
- R8: Visão geral e Projeto usam o mesmo comportamento e aviso de 1 MiB.
  Sem novo cálculo, regra normativa, schema, dependência ou política de segurança.

## Aceite

- [x] Sessão inicial carrega JSON válido.
- [x] Projeto preenchido, alimentação isolada, dados gerais personalizados e
      plano/resultados exigem confirmação; antes dela não há mutação.
- [x] Cancelar preserva projeto, resultados, assinatura e plano.
- [x] Troca A/B de arquivo, remoção, alterações no projeto/plano e rerun não
      reutilizam confirmação antiga.
- [x] Arquivo inválido, excesso e erro inesperado preservam o estado e mensagens seguras.
- [x] Backup é exportável e reimportável; download não confirma; falha é segura.
- [x] Confirmar aplica uma vez e preserva o contrato de resultados/plano.
- [ ] Rascunhos de edição não são perdidos no navegador: estado retido no
      servidor testado e rascunho de ambiente conferido no beta; QA manual
      de rascunho de carga não realizado (cobertura automatizada existente).
- [x] Regressões nas duas páginas, ferramentas, suíte e documentação passam.
- [x] Revisão e autorizações humanas recebidas; PR #66 integrado e QA dirigido no beta realizado.

Ver resultados automatizados, evidências e limites em review.md.

Estado de 01/11/2026: integração concluída. O item de rascunhos conserva a
limitação manual indicada acima; ver [encerramento](../../../docs/encerramento-ec08.md).
