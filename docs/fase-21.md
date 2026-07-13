# Fase 21 - Governanca do desenvolvimento assistido por IA

## Objetivo

Formalizar o uso de agentes de IA no desenvolvimento do EletroCopilot sem
alterar comportamento do aplicativo.

## Entregas

- `AGENTS.md` como fonte permanente de instrucoes para agentes.
- `CLAUDE.md` como adaptador curto.
- Estrutura piloto `openspec/`.
- Mudanca piloto `openspec/changes/appsec-beta-readonly/`.
- Loops supervisionados em `.agent/loops/`.
- Documentacao do portao de aprovacao.
- Testes leves de consistencia dos arquivos de governanca.

## Decisoes

- OpenSpec fica em modo piloto documental; nenhuma ferramenta externa foi
  instalada.
- As fases anteriores à Fase 21 não foram migradas.
- Loop Engineering e supervisionado, limitado e sujeito a regra de parada.
- Auditorias ficam separadas da implementacao.
- A proxima fase recomendada e uma auditoria AppSec somente leitura da beta.

## Fora do escopo

Esta fase nao altera produto, motor, calculos, dominio, Streamlit, JSON, CSV,
relatorios, dependencias, CI, `uv.lock`, configuracao do Community Cloud,
privacidade, banco, PDF ou IA no produto.

## Validacao esperada

Executar Black, Ruff, MyPy, suite completa, cobertura informativa, MkDocs strict,
`git diff --check` e verificacao do fluxo Git.
