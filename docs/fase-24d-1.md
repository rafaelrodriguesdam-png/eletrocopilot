# Fase 24D-1 — Agregação descritiva de corrente por fase

Esta subfase agrega, por fase disponível do sistema de alimentação, correntes
de circuitos já calculadas conforme um `PlanoLigacoesCircuitos` explícito. Ela
não calcula corrente novamente, não escolhe ou altera fases e não sugere
melhorias.

Em uma ligação **1F+N**, a corrente contribui somente para a fase declarada.
Em uma ligação **2F sem neutro**, a mesma corrente do ramo contribui
integralmente para cada uma das duas fases. Portanto, um circuito de 10 A em
F1-F2 produz 10 A em F1 e 10 A em F2; isso não representa soma de potência nem
corrente total do circuito.

Todas as fases disponíveis aparecem no resultado. Uma fase sem carga aparece
com `CorrenteA(0)`. Planos parciais preservam explicitamente os circuitos
pendentes, sem criar ligação, inferir fase ou corrente.

O resultado é descritivo e aritmético, não normativo. Ligações 3F são
bloqueadas explicitamente, assim como ligações multifásicas com neutro, que
continuam fora do suporte da 24C.

Métricas descritivas de desequilíbrio ficam para a Fase 24D-2; integração
reproduzível, interação de balanceamento manual e regressões finais permanecem
nas subfases seguintes da 24D. Limiares normativos, classificação e seleção ou
sugestão automática não pertencem à 24D. Condutores, proteção e demais decisões
de projeto permanecem posteriores, incluindo a Fase 24E.
