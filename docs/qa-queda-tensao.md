# Teste dirigido da queda de tensão por trecho

Etapa implementada localmente em 19/11/2026. Executar este roteiro na beta
somente após integrar/publicar a interface. Nenhum passo abaixo foi registrado
como QA remoto concluído. Use somente dados fictícios e guarde o JSON antes
de substituir um projeto de teste.

## Caminho básico

1. Carregar o exemplo residencial e gerar resultados.
2. Em **Circuitos e fases**, informar 50 m de ida para `CIR-ILU-01` e salvar
   a ligação entre F1 e F2 sem neutro. Os outros circuitos podem ficar sem ligação.
3. Abrir **Queda de tensão do trecho — modelo acadêmico**. Conferir que os
   campos novos estão vazios e não há valor numérico para os circuitos pendentes.
4. Selecionar `CIR-ILU-01` e digitar o conjunto sintético da tabela abaixo.
   Confirmar explicitamente a hipótese e salvar. Esses números são dados
   fabricados para teste, sem relação com tabela ou cabo comercial.

| Campo | Dado sintético |
| --- | --- |
| Material | Cobre |
| R por condutor | 2 Ω/km |
| X por condutor | 1 Ω/km |
| Seção de referência | 10 mm² |
| Temperatura do condutor | 70 °C |
| Frequência dos parâmetros | 60 Hz |
| Identificação do cabo | Cabo fictício |
| Disposição | Dois condutores iguais |
| Fonte / revisão | Fonte sintética / 1 |
| cos φ | 1 |
| Justificativa da hipótese | Hipótese fictícia revisada |

5. Conferir o estado **Calculado**, sem comparação enquanto não houver limite.
   A tensão e a corrente da memória devem corresponder à ligação atual,
   e a estimativa em volts corresponde a uma resistência de laço sintética
   de 0,2 Ω multiplicada pela corrente apresentada. O teste automatizado faz
   essa conferência numérica independente.
6. Selecionar a memória desse circuito. Conferir fonte, revisão, condições,
   comprimento de ida, fases, hipótese e quatro passos do Ledger.
7. Declarar um critério sintético de 99%, com referência e justificativa do
   escopo. Conferir **Dentro do limite declarado do trecho**. Alterar para
   0,0001% e conferir **Acima do limite declarado do trecho**. Nenhum dos
   estados significa aprovação normativa do projeto.

## Revisão e remoção

- Salvar sem confirmar a hipótese: deve haver erro e nenhum parâmetro novo salvo.
- Digitar R igual a zero, negativo, NaN ou vazio: deve haver erro. Se já havia
  dados salvos, a tabela continua usando esses dados, sem aplicar o rascunho inválido.
- Digitar X igual a zero: deve exigir justificativa explícita.
- Remover o comprimento: a queda deve ficar pendente sem zero substituto.
- Remover o plano: não deve permanecer estimativa calculada com corrente antiga.
- Alterar a composição com um novo ambiente: antes de gerar novamente, o painel
  deve ficar oculto pelo bloqueio de resultados desatualizados. Após gerar,
  revisar o plano, o percurso e os parâmetros antigos antes de obter nova estimativa.
- Trocar de circuito no formulário: nenhum valor deve ser copiado de outro circuito.
- Exportar/importar JSON: parâmetros e comprimento devem permanecer; a estimativa
  deve ser refeita após gerar resultados e declarar o plano atual.
- Conferir que os quatro CSVs e o PDF geral mantêm o contrato anterior, sem queda.

## Aplicabilidade e usabilidade

- Com o conjunto sintético, usar R igual a `1e12` Ω/km: o resultado bruto deve
  ficar **Fora da aplicabilidade**, sem truncar a porcentagem em 100% e sem
  apresentar tensão final negativa. Esse é um teste operacional artificial.
- Conferir os textos, unidades, foco do teclado e leitura em tela estreita.
- Registrar navegador, tamanho da tela, resultado observado e eventuais erros.
- Permanecem fora do modelo trifásico, queda a montante/acumulada, harmônicos,
  neutro compartilhado, retorno diferente e seleção automática de seção.
