# Revisão para publicação — EC-08

> **Estado atualizado em 01/11/2026:** EC-08 integrada pelo PR #66 no commit
> `f6c8a8b00ad92a1874d40a79d62ff74e8607e076`; CI da main nº 198 aprovada e
> QA dirigido no beta realizado. Consulte o [encerramento](../../../docs/encerramento-ec08.md).
> O texto abaixo preserva o checkpoint histórico anterior à publicação.

Data: 31/10/2026. Estado: implementação local; revisão e autorização humanas pendentes.
Base: `c0d6811f840dca66bbb70e81ca6bf7969225bc2f`.
Branch remota existente: `feat/confirm-json-project-replacement`.

## Resultado

A importação valida o JSON antes de oferecer confirmação. Quando há trabalho,
mostra o aviso de substituição, backup e ações explícitas de confirmar/cancelar.
A sessão inicial mantém carga direta. Edição ativa bloqueia a substituição.

Um candidato imutável guarda o bundle validado, a identidade do upload (ID e
SHA-256 dos bytes), o contexto canônico apresentado e um token único dos botões.
O contexto inclui nome, tensão, critérios, ambientes/cargas, alimentação, plano,
resultado e assinatura. É uma identidade de prevenção de perda separada dos
digests técnicos. As verificações globais invalidam o candidato após mudanças
mesmo ao navegar por outras páginas. Troca/remoção do upload e nova solicitação
não reaproveitam controles antigos. Outro carregamento limpa o candidato.
Confirmar consome o candidato e agenda uma única carga pelo mecanismo existente.

O backup chama o exportador atual. Salva entradas e plano suportado; não salva
resultados ou rascunhos. Download usa on_click="ignore". Falha de exportação
mostra mensagem controlada e permite cancelar ou confirmar sem backup.

## Estado e procedência

- Main e branch remota foram consultadas: ambas permaneciam no SHA base.
- Repositório observado privado; visibilidade e permissões não alteradas.
- Todos os 607 hashes do inventário do pacote conferidos sem diferença.
- O ZIP contém fontes, sem .git. A implementação usa essa cópia, preservando uma
  cópia original para comparação. Não se declara checkout local de uma branch.
- Nenhuma escrita Git, commit, PR, integração, implantação ou novo serviço.
- EC-01–EC-06 integradas; EC-07 pendente; EC-08 implementada somente localmente.

## Matriz requisito e teste

Arquivo novo: `tests/unit/presentation/test_streamlit_json_replacement.py`.
Todos os cenários parametrizados exercitam Visão geral e Projeto.

| Requisito | Evidência |
| --- | --- |
| R1 | partial_work_requires_confirmation: nome, tensão, critérios, alimentação, ambientes; zero_environments_with_technical_state: plano, resultado ou assinatura isolados |
| R2 | invalid_upload_clears_candidate: schema, conteúdo e excesso; testes originais de bytes, pré-leitura e falhas seguras preservados |
| R3 | partial_work_requires_confirmation, confirmation_clears_results_once e zero_environments: espera/cancelamento preservam entradas e estado; backup com plano também verifica preservação |
| R4 | upload_change_invalidates_candidate: bytes A/B, novo upload com mesmos bytes/nome e remoção com clique obsoleto; state_change_rejects_stale_confirmation: nome, critérios, plano, resultados e edição; second_request: novo token e exemplo invalidam candidato |
| R5 | backup_round_trip_does_not_authorize: bytes reais do exportador, reimportação e clique de download; backup_failure: mensagem segura, cancelamento e confirmação conscientes; confirm_restores_imported_plan: backup preserva plano real |
| R6 | confirmation_clears_results_once: sem resultados/assinatura antigos, rerun não reaplica; confirm_restores_imported_plan: bundle importa plano; regressão anterior sem plano agora confirma antes de limpar plano antigo |
| R7 | initial_session_imports_without_confirmation; active_edit_blocks_import: ambiente/carga, alvo e rascunho retido no servidor preservados |
| R8 | cenários em ambas as páginas; regressões originais do limite de 1 MiB; comparação dos arquivos preserva núcleo, JSON, schemas e dependências |

Quatro testes anteriores foram atualizados para clicar explicitamente em
Confirmar substituição antes de suas verificações originais; foram acrescentadas
assertivas de preservação antes desse clique. Nenhum helper confirma por conta
própria. Duas checagens de arquitetura detectaram a palavra inglesa "authorize"
em um comentário: o comentário foi reescrito, sem relaxar as checagens.

## Validação

- Baseline: 233 testes passaram.
- T1 antes da implementação: 12 falhas esperadas e 2 aprovações.
- T2: 244 testes passaram.
- T3 antes do backup: 4 falhas esperadas; após implementação, 22 passaram.
- T4: 54 novas regressões passaram; execução com jornadas antigas: 150 passaram.
- Focado final: 325 testes passaram.
- Suíte completa final: 1.561 passaram; 24 ignorados por falta de PowerShell.
- Black: 248 arquivos sem necessidade de formatação; Ruff: passou.
- MyPy: sem erros em 247 arquivos.
- MkDocs strict: passou. O tema emitiu aviso informativo de fim de suporte futuro;
  nenhuma dependência foi alterada nesta fase.
- Patch: git apply --check --whitespace=error-all passou contra a cópia original.
  É uma checagem sem aplicação, usada porque o pacote não tem metadados Git.
- Diff real comparado arquivo por arquivo: somente o escopo declarado.

A interrupção do ambiente ocorreu após a execução focada dos ajustes. O acesso
foi recuperado, os arquivos foram conferidos e as verificações finais retomadas.

## Escopo e segurança

Código produtivo: somente app.py e state/json_replacement.py na apresentação.
Domínio, aplicação, engenharia, regras, schemas, json_local.py, configurações de
segurança, pyproject.toml e uv.lock permanecem idênticos à base. SHA-256 e UUID
são biblioteca padrão; o token é apenas identidade de widget, sem cálculo elétrico.
O limite de 1 MiB e ambas as validações do importador foram preservados.

A conferência é local e dirigida. Não demonstra conformidade integral com a
NBR 5410, certificação elétrica ou ausência de todos os riscos de segurança.
Não foram usados dados reais nem executados testes ofensivos no beta.

## Limites e próximos passos

- AppTest não reproduz os buffers de formulário no navegador. O teste de rascunho
  verifica o estado retido no servidor; QA manual com edição não salva permanece
  necessário. O clique de download é simulado; não prova transferência no navegador.
- QA visual e download real no beta não realizados. Roteiro em docs/interface-qa.md.
- CI remota da EC-08 não executada: depende de commit/PR autorizados.
- EC-07 continua pendente: controle operacional não equivale a proteção técnica.
- Para publicar, reconferir main/head remotos e os hashes finais antes de qualquer
  atualização de branch; examinar divergências se houver avanço.

O AGENTS.md exige: “Before commit, a human must review”. Este relatório, o diff
real, o contrato e os logs formam a entrega para essa revisão. Commit e abertura
de PR aguardam autorização específica. Integração e implantação têm gates próprios.
