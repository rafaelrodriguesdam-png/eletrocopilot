# Fase 24E — Sugestão determinística de balanceamento

## Objetivo

Oferecer uma sugestão reprodutível de redistribuição de fases para circuitos
monofásicos já calculados, como apoio à revisão humana do plano manual existente.

A fase não altera o plano de ligações, não persiste resultados derivados no
JSON e não executa cálculos elétricos na interface.

## Contrato da sugestão

A sugestão consome somente o resultado reproduzível atual, incluindo correntes
já calculadas, plano manual de ligações e fases disponíveis. Ela considera
para redistribuição os circuitos monofásicos calculados; os demais circuitos
calculados contribuem como base fixa nas fases já declaradas. Uma ligação 2F
fixa contribui às duas fases, conforme o agregador descritivo existente.
Circuitos trifásicos continuam fora do escopo.

O plano manual é a referência comparada. A proposta é apresentada somente para
revisão: não há aplicação automática, gravação no plano ou mudança de
`session_state`.

## Estratégia determinística

Os circuitos são ordenados canonicamente por identificação. A qualidade da
distribuição é comparada, nesta ordem:

1. menor corrente máxima entre as fases;
2. menor amplitude entre a maior e a menor corrente;
3. menor soma das diferenças absolutas entre pares de fases;
4. desempate canônico pelas fases atribuídas.

O score do plano manual e o da proposta incluem a mesma base fixa. A soma
Decimal preserva a precisão necessária às contribuições calculadas, sem
depender da precisão do contexto externo.

Com até 12 circuitos elegíveis, a busca é exata e a solução é marcada como
ótima para esse objetivo. Acima desse limite, a fase usa uma heurística
determinística: ordenação decrescente por corrente, alocação gulosa com os
mesmos critérios e movimentos locais determinísticos. Nesse caso, a interface
declara explicitamente que não há garantia de ótima global.

Quando o plano manual completo já é tão bom quanto a proposta, o resultado é
`no_improvement`; nenhuma mudança é sugerida como melhoria.

## Apresentação

A interface Streamlit recebe a sugestão pronta por um presenter somente leitura.
Ela mostra o método usado, o aviso de otimalidade aplicável e as mudanças
propostas, sempre com a indicação de que é necessária revisão manual.
Quando existe referência manual, mostra os totais prontos de antes/depois por
fase, identificados como soma das magnitudes estimadas dos circuitos. Não se
trata de soma fasorial ou de corrente resultante. A interface não recalcula
esses valores.

## Limites

A Fase 24E não:

- aplica ou persiste automaticamente o plano sugerido;
- trata ligação trifásica;
- seleciona condutores, disjuntores, DR, DPS ou eletrodutos;
- calcula queda de tensão;
- declara conformidade completa com a ABNT NBR 5410;
- substitui validação profissional.

## Validação

A implementação foi integrada pela PR #46 no commit
`8f79b066395053e9724280135413bdde321bfe1f`.

Evidências registradas na integração:

- 1.337 testes aprovados com `uv run pytest`;
- Black, Ruff, MyPy e MkDocs strict aprovados localmente;
- CI #122 concluída com sucesso.

A cobertura inclui busca exata, desempate canônico, preservação do plano manual,
sinalização de ausência de melhoria, caminho heurístico determinístico e
apresentação sem aplicação do plano.
