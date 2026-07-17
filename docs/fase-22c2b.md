# Fase 22C.2b - Política de segurança documental

## Objetivo

Criar uma política de segurança honesta para o EletroCopilot e um procedimento
privado para comunicação de possíveis vulnerabilidades, sem alterar o
comportamento do produto.

## Contexto

O EletroCopilot é um MVP acadêmico, privado e não comercial. O repositório é
privado e existe uma beta privada no Streamlit Community Cloud. A aplicação
atual não possui API própria, banco de dados, autenticação própria ou IA
integrada.

A auditoria da Fase 22C.1 registrou `OPS-GH-001`: ausência de um
`SECURITY.md` na raiz do repositório e, consequentemente, de orientação formal
para relatos de vulnerabilidade. As Fases 22C.2a.1 e 22C.2a.2 trataram achados
de dependências de desenvolvimento sem expandir o escopo para essa política.

## Escopo implementado

- criação de `SECURITY.md` na raiz;
- definição das versões atualmente suportadas;
- definição do canal privado sem inventar endereço ou serviço;
- conteúdo mínimo e conteúdo proibido em relatos;
- limites para testes de segurança;
- processo interno de triagem, correção e validação;
- limitações acadêmicas e ausência de garantias comerciais;
- documentação OpenSpec da mudança;
- atualização do índice, roadmap e navegação da fase.

## Decisões

### Política e documentação técnica têm responsabilidades diferentes

O novo `SECURITY.md` orienta comunicação e tratamento de vulnerabilidades. O
arquivo `docs/security.md` continua descrevendo a arquitetura técnica de
segurança. Não houve substituição ou alteração desse documento.

### Contato sem canal inventado

O relato deve usar um canal privado previamente acordado com o responsável pelo
repositório. Se esse canal ainda não existir, a pessoa deve solicitar um meio
privado sem revelar detalhes da vulnerabilidade na primeira mensagem.

Não foram inventados e-mail, formulário, usuário, canal de atendimento ou
prazo.

### Suporte limitado ao estado vigente

Somente a `main` mais recente e a beta privada correspondente são consideradas
suportadas. Commits antigos, branches antigas, forks e cópias modificadas não
possuem suporte prometido.

### Testes locais e fictícios

Testes são autorizados apenas em cópia local própria ou laboratório temporário
expressamente autorizado, sempre com dados fictícios. Testes remotos na beta,
DoS, carga, varredura, engenharia social, tentativa de credenciais, acesso a
dados de terceiros e ações destrutivas permanecem proibidos.

### Divulgação coordenada sem garantia jurídica

A divulgação coordenada é solicitada como prática de colaboração. Ela não é
apresentada como garantia jurídica de confidencialidade, imunidade ou
*safe harbor*.

## Processo documentado

O procedimento cobre:

1. recebimento privado;
2. triagem;
3. reprodução segura;
4. classificação;
5. contenção, quando necessária;
6. correção em branch própria;
7. testes;
8. revisão humana;
9. validação;
10. eventual divulgação coordenada.

A beta privada pode ter o compartilhamento temporariamente suspenso diante de
risco relevante.

## Estado de OPS-GH-001

`OPS-GH-001` foi **endereçado documentalmente pela Fase 22C.2b**. O
`SECURITY.md` torna-se a política oficial do repositório quando estiver presente
na `main`.

A revisão humana do conteúdo foi aprovada antes do commit. Essa aprovação não
afirma que a integração já tenha ocorrido.

Esse estado representa o tratamento de uma lacuna documental. Não representa
correção técnica de vulnerabilidade nem comprovação de segurança completa.

## Arquivos

Criados:

- `SECURITY.md`;
- `docs/fase-22c2b.md`;
- `openspec/changes/document-private-security-policy/proposal.md`;
- `openspec/changes/document-private-security-policy/specification.md`;
- `openspec/changes/document-private-security-policy/design.md`;
- `openspec/changes/document-private-security-policy/tasks.md`.

Atualizados:

- `docs/index.md`;
- `docs/roadmap.md`;
- `mkdocs.yml` somente para navegação.

## Fora do escopo

- correção técnica ou nova auditoria de segurança;
- alteração de código, testes, dependências, CI ou deploy;
- alteração de Streamlit, cálculos, JSON, CSV ou relatórios do produto;
- criação de canal de atendimento, SLA ou programa de recompensas;
- testes remotos ou acesso a configurações administrativas.

## Evidências e validações

A implementação deve passar por:

```powershell
work\uv-runtime\Scripts\uv.exe run --frozen black --check .
work\uv-runtime\Scripts\uv.exe run --frozen ruff check .
work\uv-runtime\Scripts\uv.exe run --frozen mypy src tests
work\uv-runtime\Scripts\uv.exe run --frozen pytest
work\uv-runtime\Scripts\uv.exe run --frozen mkdocs build --strict
git diff --check
git status --short
git diff --name-status
git diff -- src tests .github .streamlit scripts pyproject.toml uv.lock
```

Os resultados são registrados no relatório de execução da fase. A revisão
humana do conteúdo foi aprovada antes do commit; a integração na `main`
permanece como etapa posterior.

Resultado desta implementação:

- Black: 130 arquivos permaneceram inalterados;
- Ruff: nenhuma ocorrência;
- MyPy: 129 arquivos verificados sem erros;
- Pytest: 595 testes aprovados;
- MkDocs: build estrito aprovado;
- verificações de diff: executadas antes da revisão humana;
- cobertura: não medida, pois o comando solicitado não incluiu `pytest-cov`.

## Limitações e pendências

- não existe canal de segurança formal dedicado;
- não existe SLA, monitoramento 24 horas ou programa de bug bounty;
- a fase não verifica configurações administrativas do GitHub ou Streamlit;
- a política não elimina vulnerabilidades nem substitui auditorias futuras;
- o `SECURITY.md` deve ser revisado se surgirem API, banco, autenticação, IA
  integrada, deploy público, upload de arquivos reais ou novas versões
  suportadas;
- a oficialização de `OPS-GH-001` depende da integração na `main`.
