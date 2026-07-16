# Tasks - dependency-and-beta-operational-audit

- [x] Confirmar contexto inicial
  - Files: Git metadata only
  - Criterion: branch obrigatoria e estado inicial conhecidos
  - Test: `git branch --show-current`, `git status --short`
  - Risk: documentar auditoria na branch errada
  - Completed when: branch `fase-22c1-auditoria-dependencias-beta` foi
    confirmada

- [x] Ler arquivos obrigatorios
  - Files: governanca, auditoria, dependencia, CI, Streamlit e README
  - Criterion: escopo e proibicoes conhecidos antes de documentar
  - Test: revisao local
  - Risk: repetir ou contradizer mitigacoes AppSec anteriores
  - Completed when: arquivos obrigatorios foram consultados

- [x] Inventariar dependencias
  - Files: `pyproject.toml`, `uv.lock`, `work/security-audit/*`
  - Criterion: producao, desenvolvimento, transitivas e totais registrados
  - Test: `uv tree --frozen`, `uv export --frozen`
  - Risk: alterar lockfile ou dependencias
  - Completed when: inventario temporario foi gerado em `work/security-audit/`

- [x] Executar pip-audit isolado
  - Files: `work/security-audit/*`
  - Criterion: producao e conjunto completo auditados com PyPI e OSV
  - Test: `uv tool run pip-audit`
  - Risk: usar `--fix` ou instalar ferramenta no projeto
  - Completed when: codigos de saida e achados foram registrados

- [x] Inspecionar higiene de segredos
  - Files: arquivos rastreados pelo Git
  - Criterion: categorias sensiveis verificadas sem expor valores
  - Test: `git ls-files`, `git check-ignore`, busca redigida
  - Risk: copiar possivel segredo para documentacao
  - Completed when: nenhum segredo real foi confirmado

- [x] Documentar auditoria e checklists
  - Files: `docs/fase-22c1.md`, OpenSpec, `docs/index.md`,
    `docs/roadmap.md`, `mkdocs.yml`
  - Criterion: achados, limitacoes, GitHub e Streamlit Cloud documentados
  - Test: revisao humana
  - Risk: afirmar seguranca completa ou configurar ferramenta externa
  - Completed when: documentacao existe e nao altera produto

## Validation

- [x] `mkdocs build --strict`: passou.
- [x] `git diff --check`: passou sem saida.
- [x] `scripts/git-flow.ps1 verificar`: passou usando
  `powershell -NoProfile -ExecutionPolicy Bypass -File`, sem alterar a politica
  permanente do sistema.

## Dependencies

A fase depende da auditoria AppSec anterior e das mitigacoes 22B.1 a 22B.4a,
mas nao depende de nova implementacao.

## Stop Rule

Parar se for necessario atualizar dependencia, alterar `pyproject.toml`,
alterar `uv.lock`, mudar codigo, mudar testes, configurar GitHub/Streamlit,
executar Git de escrita, expor possivel segredo ou fazer deploy.
