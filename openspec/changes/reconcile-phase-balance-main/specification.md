# Contrato de aceitação

Estado: contrato aprovado pelo usuário em 26/10/2026 antes da implementação.

R1. A sugestão deve otimizar o plano completo no escopo já suportado:
redistribuir circuitos monofásicos elegíveis e manter a contribuição dos
demais circuitos calculados nas fases em que já estão ligados. Uma ligação
2F fixa contribui para as duas fases, conforme o agregador existente.

R2. O score da referência manual, o score da proposta e os totais exibidos
devem usar a mesma base fixa e a mesma política de agregação. Após aplicar e
recalcular, os totais devem coincidir com os do agregador técnico independente.

R3. Preservar a ordem de objetivos e o desempate canônico existentes. A busca
exata permanece limitada a até 12 circuitos elegíveis. Acima desse limite,
identificar a heurística determinística e não prometer ótimo global.

R4. A comparação antes/depois deve vir pronta da camada técnica. Exibi-la
somente quando a referência manual estiver disponível, com identificação
explícita de soma das magnitudes estimadas. A interface não calcula correntes.

R5. Aplicar exige confirmação humana. Cancelar preserva o plano e os resultados.
Rejeitar uma sugestão desatualizada sem alterar entradas. A aplicação válida
invalida resultados anteriores e exige nova geração pelo fluxo normal.

R6. Preservar JSON 1.4 e schemas históricos, campos de pontos TUG e analogia,
reconciliação legada e identidades de entrada. Nenhum resultado derivado novo
será persistido. Cobrir o fluxo com os campos atuais do domínio e da UI.

R7. Reconciliar documentos sem substituir as decisões mais recentes da main:
beta disponível, limites normativos, aceite acadêmico e revisão profissional
pendente para eventual uso profissional. Não alterar gates ou fontes por
efeito colateral.

R8. A entrega deve passar em testes focados, suíte completa, importação da
interface, Black, Ruff, MyPy e MkDocs estrito. Conferir o diff final contra a
main usada como base e verificar que não há mudanças fora do escopo.

## Casos de aceitação

- Oracle independente para circuitos móveis com contribuição 2F fixa.
- Totais da proposta iguais aos do agregador após aplicação e recálculo.
- Resultado e desempate independentes da ordem de entrada.
- Limites de 12 e 13 circuitos identificam busca exata e heurística.
- Referência manual ausente não gera comparação antes/depois inventada.
- Confirmação, cancelamento e rejeição por estado desatualizado na interface.
- Aplicação seguida de invalidação e regeneração normal.
- Regressões da G7 e de importação/exportação JSON continuam aprovadas.
