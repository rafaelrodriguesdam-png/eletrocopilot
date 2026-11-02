# EC-08 — Confirmar substituição de projeto por JSON

> **Estado atualizado em 01/11/2026:** EC-08 integrada pelo PR #66 no commit
> `f6c8a8b00ad92a1874d40a79d62ff74e8607e076`; CI da main nº 198 aprovada e
> QA dirigido no beta realizado. Consulte o [encerramento](../../../docs/encerramento-ec08.md).
> O texto abaixo preserva o checkpoint histórico anterior à publicação.

Estado: contrato e criação da branch aprovados. Branch criada na base indicada.
Implementação local concluída; validações e revisão registradas em review.md.
Sem commit, PR, integração ou implantação desta fase.
Base verificada: main c0d6811f840dca66bbb70e81ca6bf7969225bc2f, em 31/10/2026.
Branch de trabalho remota: feat/confirm-json-project-replacement.

## Problema

O relatório Revisao_completa_EletroCopilot_2026-10-27.pdf recomenda prevenir perda
acidental na importação JSON. A leitura de _render_json_import confirma que um
arquivo válido é agendado para substituir o projeto ao clicar em Carregar JSON
importado. O exemplo residencial já possui confirmação em projeto preenchido.
Trata-se de melhoria de prevenção de perda, sem alegar corrupção do importador.

## Resultado pretendido

Quando houver trabalho existente, validar o arquivo, mostrar o aviso de
substituição e oferecer baixar os dados atuais, confirmar ou cancelar. O usuário
pode desistir sem perder projeto, resultados ou plano. A confirmação vale apenas
para o arquivo e o estado do projeto apresentados nessa etapa.

## Escopo

Somente apresentação/orquestração da importação, estado transitório, testes e
orientação de QA. Preservar domínio, engenharia, schemas, exportadores, limite de
1 MiB e configurações de segurança. Não implementar undo persistente, autosave,
novos serviços, dependências, alteração do exemplo ou refatoração geral do app.

O JSON de backup preserva entradas e o plano suportado pelo exportador existente;
não é uma cópia dos resultados derivados, nem inclui edição ainda não salva.
Se o estado atual não puder ser exportado, informar o motivo sem modificar o
projeto e permitir cancelar ou confirmar conscientemente.
