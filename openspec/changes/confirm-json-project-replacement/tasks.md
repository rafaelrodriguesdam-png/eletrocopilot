# Tarefas — EC-08

- [x] Ler relatório e fluxo atual; confirmar SHA da main.
- [x] Preparar proposta, requisitos, design e aceite.
- [x] Obter aprovação do contrato e da criação da branch proposta.
- [x] Confirmar base e branch, conferir arquivos e executar baseline focado.
- [x] T1: acrescentar regressões de confirmação/cancelamento e casos vazios/parciais.
- [x] T2: implementar candidato transitório, identidade e aplicação única.
- [x] T3: oferecer backup e mensagens; proteger edição e erros.
- [x] T4: verificar mudanças de arquivo/projeto/plano e regressões nas duas páginas.
- [x] Executar verificações, suíte, documentação e whitespace; revisar diff real.
- [x] Obter autorização específica e publicar commit/PR #66.
- [x] Integrar por fast-forward e executar QA dirigido no beta após autorização específica.

## Encerramento confirmado em 01/11/2026

PR #66 integrado em `f6c8a8b00ad92a1874d40a79d62ff74e8607e076`;
CI nº 197 e nº 198 aprovadas, com 1.585 testes em cada execução.
QA dirigido e seus limites em [encerramento](../../../docs/encerramento-ec08.md).
EC-07 continua pendente. Não houve confirmação direta do SHA do processo no painel.

## Checkpoint histórico de implementação local — 31/10/2026

O registro abaixo descreve o estado anterior à publicação:

Main e branch remota conferidas no SHA base; nenhuma divergência remota.
Cópia de trabalho extraída do pacote (sem .git); 607 hashes conferidos.
T1–T4 implementadas localmente, uma tarefa por vez. Nenhuma operação de escrita
Git foi executada. Registros de validação e limitações em review.md.
Commit, PR, integração e implantação exigem autorizações específicas.
