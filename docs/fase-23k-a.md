# Fase 23K-A — Baseline e matriz normativa

## Objetivo

Consolidar o estado real do MVP após a Fase 23J antes de criar o modelo de
achados normativos e a tela de revisão.

A fase é documental. Ela não altera motor, cálculos, regras, JSON, CSV,
Streamlit ou dependências.

## Problemas tratados

O inventário encontrou documentos que ainda descreviam:

- repositório privado;
- beta privada;
- ausência de deploy público;
- Fase 23K apenas como tela;
- planos antigos sem uma baseline única.

Essas descrições ficaram incompatíveis com a exposição pública atual e com as
decisões tomadas após a Fase 23J.

## Artefatos

- `baseline-mvp-pos-fase-23j.md`;
- `matriz-normativa.md`;
- `casos-referencia/REF-HOUSE-PEDRO-RAFAEL-001.md`;
- atualização do README, índice, roadmap e documentos operacionais da beta;
- registro da decomposição da Fase 23K.

## Decisões

- a baseline nova prevalece sobre descrições históricas conflitantes;
- documentos antigos continuam disponíveis como histórico;
- o projeto Pedro/Rafael permanece `IN_REVIEW`;
- a NBR 5444 permanece apenas como referência histórica;
- a NR-10 futura não é aplicada antes da vigência;
- a norma EDP de edificações coletivas não será usada no MVP individual;
- a norma EDP para edificações individuais precisa de revisão própria;
- normas licenciadas continuam fora do repositório;
- a Fase 23K deve começar por domínio e aplicação, não pela interface.

## Próximas subfases

### 23K-B — Modelo de achados

Criar estados, severidades, evidências e identificadores estáveis.

### 23K-C — Caso de uso de revisão

Gerar um resultado imutável e determinístico a partir de projeto, resultados,
Ledgers, bloqueios, ruleset e fontes.

### 23K-D — Presenter e tela

Apresentar entradas, resultados, hipóteses, achados, bloqueios, ruleset e
fingerprints sem recalcular regras na interface.

### 23K-E — Gate de governança

Validar concordância entre motor, Ledger, relatórios e interface, registrar
revisão humana e definir o gate para a Fase 24A.

## Validações previstas

```text
uv run black --check .
uv run ruff check .
uv run mypy src
uv run pytest -q --tb=short
uv run mkdocs build --strict
git diff --check
```
