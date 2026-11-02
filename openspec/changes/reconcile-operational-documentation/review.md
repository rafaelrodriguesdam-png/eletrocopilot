# Revisão para publicação — DOC-01

Estado: atualização documental implementada localmente, sem commit ou PR.
Base: f6c8a8b00ad92a1874d40a79d62ff74e8607e076.
Branch proposta: docs/reconcile-operational-status (ainda não criada).
Implementação autorizada pelo usuário em 01/11/2026.

## Alteração

A documentação de beta chamava o repositório de público e os checkpoints da EC-08
continuavam apresentando commit/PR/integração como pendentes. Os textos atuais
agora registram código privado, PR #66 integrado, CI da main nº 198 aprovada e QA
dirigido, com uma página de encerramento acessível pelo MkDocs.

Foram preservados os corpos originais da proposta e da revisão histórica da EC-08,
com um aviso datado no início. As tarefas operacionais concluídas foram marcadas;
o aceite amplo de rascunhos continua com a limitação do QA manual de carga.
EC-07 permanece pendente. O SHA do processo Streamlit continua explicitamente
inferido, sem alegação de confirmação direta pelo painel.

## Evidências e critérios

| Critério | Evidência |
| --- | --- |
| D1: acesso e visibilidade distintos | GitHub get_repo reconferiu private; descrição do beta não inventa política de compartilhamento |
| D2: estado EC-08 | PR #66 fechado e integrado em f6c8a8b; CI nº 198 reconferida com success; encerramento registra 1.585 testes remotos |
| D3: preservar histórico | Comparação de bytes confirmou que os corpos originais de proposal.md/review.md da EC-08 permanecem como sufixos integrais |
| D4: EC-07 e SHA remoto | Pendências mantidas em beta, checklist, encerramento e tarefas |
| D5: alcance de QA | Registro de 31/10 distingue navegador, automação e cenários não executados; nenhum novo QA remoto nesta fase |
| D6: navegação e links | Entrada MkDocs adicionada; alvos relativos conferidos e HTML das três páginas inspecionado |
| D7: escopo | Apenas Markdown e mkdocs.yml; fontes, testes, schemas, uv.lock, pyproject.toml e configurações do app idênticos à base |

## Verificações

- Black: 248 arquivos sem necessidade de formatação.
- Ruff: passou.
- MyPy: sem erros em 247 arquivos.
- Suíte completa: 1.561 aprovados e 24 ignorados por falta de PowerShell (89,05 s).
- MkDocs strict: passou; tema emitiu o aviso informativo já existente de suporte futuro.
- Alvos relativos dos Markdown alterados: existentes.
- HTML de beta-remota, checklist-deploy-streamlit e encerramento-ec08: conteúdo esperado conferido.
- Patch: aplicação em modo de checagem e whitespace sem erros contra a cópia da base.
- Diff sem alterações de código ou dependências; checkpoints históricos preservados.

Não foram criados testes de implementação para prosa. A suíte existente e as
ferramentas foram executadas conforme o AGENTS.md. Os resultados remotos da EC-08
são evidências históricas; não se declara CI remota da DOC-01 antes de seu PR.

## Procedência e limites

A manutenção do ambiente removeu a cópia de trabalho anterior. Os fontes foram
recuperados do pacote salvo e os 578 blobs foram conferidos contra a árvore da
main atual antes de editar. Não há .git nessa cópia e nenhuma referência remota
foi alterada. A branch será criada na base reconferida somente após autorização.

Esta fase não altera produto, norma, cálculos, parâmetros, segurança, permissões,
visibilidade, infraestrutura ou custos. Não repete os testes no beta nem amplia
suas conclusões. Reversão futura seria documental, sem migração de dados, e teria
sua autorização de Git própria.

## Próxima ação

Revisão humana deste diff e autorização específica para criar a branch proposta,
fazer commit e abrir PR. Integração e eventual atualização do beta exigem suas
próprias autorizações. Reconfirmar main/head antes de publicar; examinar diferenças
se a main tiver avançado. Não usar force nem inicializar um histórico substituto.
