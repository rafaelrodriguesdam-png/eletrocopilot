# Fase 23K-E — Gate de governança da fundação

## Objetivo

Fechar a fundação técnica anterior à Fase 24A com um gate determinístico e
imutável. O gate reúne as garantias já construídas nas Fases 23K-B, 23K-C e
23K-D e produz uma decisão explícita:

- `liberado`;
- `requer_revisao_humana`;
- `bloqueado`.

O gate não recalcula regras elétricas, não aprova projeto e não representa
certificação ou declaração de conformidade normativa.

## Ponto formal de parada

O estado esperado no corte atual é `requer_revisao_humana`.

Isso significa que:

- a cadeia técnica está estruturada e rastreável;
- o RulesetManifest ainda está em `DRAFT`;
- existem limitações e bloqueios declarados, como condutores finais;
- os achados ainda precisam de revisão humana;
- a Fase 24A deve começar somente após apresentação e acompanhamento do
  professor ou responsável técnico pelo projeto acadêmico.

A revisão do professor libera a continuidade acadêmica do desenvolvimento. Ela
não transforma o sistema em ferramenta certificada e não substitui validação
profissional de instalações reais.

## Verificações do gate

O gate avalia cinco grupos:

1. identidade técnica, fingerprint e RulesetManifest;
2. referências controladas ao motor, Calculation Ledger, pacote de relatórios,
   bloqueios e ruleset;
3. estado do ruleset;
4. achados técnicos pendentes, bloqueados ou não atendidos;
5. conclusão da revisão humana.

Uma divergência estrutural ou um achado não atendido de severidade alta ou
bloqueadora produz `bloqueado`. Pendências conhecidas, ruleset em `DRAFT` ou
revisão humana incompleta produzem `requer_revisao_humana`.

## Integração com a interface

O fluxo Streamlit constrói o gate a partir do mesmo
`ResidentialProjectReview` usado pela tela de revisão. Um presenter somente
leitura transforma o resultado em DTOs e a aba `Revisar projeto` mostra:

- decisão do gate;
- destino de liberação (`fase-24a`);
- verificações aprovadas, pendentes e bloqueadas;
- justificativas de cada verificação;
- aviso explícito sobre o acompanhamento do professor.

A interface não altera a decisão e não executa regras de engenharia.

## Escopo preservado

Esta fase não altera:

- fórmulas ou cálculos elétricos;
- política residencial `v0.10`;
- resultados dos casos de referência;
- JSON público `1.0`;
- memorial, materiais, CSV ou conteúdo dos relatórios;
- condutores finais, disjuntores, DR, DPS ou queda de tensão;
- banco de dados, login, PDF ou IA;
- estado `DRAFT` do ruleset.

## Validação

```text
uv run black --check .
uv run ruff check .
uv run mypy src tests
uv run pytest tests/unit/engineering/test_governance_gate.py -q
uv run pytest tests/unit/presentation/test_streamlit_governance_presenter.py -q
uv run pytest tests/unit/presentation/test_streamlit_review_journey.py -q
uv run pytest -q --tb=short
uv run mkdocs build --strict
git diff --check
```

## Próximo passo

Após a revisão humana do professor, o projeto pode iniciar a Fase 24A para
modelar o sistema de alimentação e as fases disponíveis. A liberação é
acadêmica e de desenvolvimento, não normativa ou profissional.
