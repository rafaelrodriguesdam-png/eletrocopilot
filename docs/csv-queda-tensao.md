# CSV de queda de tensão por trecho

Integrado pelo [PR #84](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/84)
na `main`, commit `226eb7ac0f3b64ce71a31d92ca30fdf207afa57f`.
O download na beta foi validado em computador em 20/11/2026;
[registro e limitações](qa-queda-tensao.md).

## Escopo e acesso

Em **Circuitos e fases**, o painel **Queda de tensão do trecho — modelo acadêmico**
oferece **Baixar queda de tensão dos trechos CSV**. O arquivo chama-se
`queda-tensao-trechos.csv`. A página precisa ter resultados residenciais atuais
para exibir o painel. O download usa a mesma avaliação pronta da tabela, sem
segunda execução do motor. O clique de download não solicita nova renderização.

O arquivo serve à conferência das estimativas e suas entradas efetivas. Não é
um projeto executivo, certificação normativa ou seleção final de cabo. A queda
é somente do trecho quadro–carga equivalente, nas hipóteses já declaradas.
Os quatro CSVs históricos, o PDF e o memorial geral mantêm seus contratos.
JSON 1.6 continua contendo somente entradas, sem resultados ou Ledger.

## Linhas e estados

- Uma linha por circuito atual, ordenada pela identificação.
- Circuitos pendentes ou que exigem revisão mantêm estado e orientação, com
  campos de corrente, tensão, percurso, parâmetros efetivos, queda e comparação
  vazios. Nenhuma ausência é substituída por zero ou valor histórico.
- Uma ligação fora do modelo e sem estimativa tem números vazios. Quando o
  próprio motor devolve uma estimativa bruta fora da aplicabilidade, os valores
  brutos permanecem no CSV; a porcentagem não é truncada em 100%.
- Sem critério declarado, as colunas de limite ficam vazias e o estado da
  comparação informa que não houve comparação.
- Parâmetros de circuitos ausentes têm linhas próprias ao fim do arquivo,
  ordenadas pela identificação, com o registro **Parâmetros de circuito ausente**.
  Seus números e parâmetros efetivos ficam vazios porque não foram aplicados.
  As declarações originais continuam no JSON até remoção explícita.
- Uma avaliação pronta sem circuitos ou parâmetros órfãos produz apenas o cabeçalho.

O exportador recebe somente `StreamlitVoltageDropEvaluation`. Não recebe o
projeto, o plano ou campos do formulário para inferir novos resultados. A página
é responsável pelo bloqueio de dados residenciais desatualizados e pela obtenção
da avaliação atual; o arquivo baixado é uma fotografia desse momento.

## Contrato das 33 colunas

A ordem dos grupos e das colunas abaixo é a ordem do arquivo.

| Grupo | Colunas |
| --- | --- |
| Identificação e disponibilidade | Registro; Circuito; Situação da queda; Orientação |
| Resultado já calculado | Queda estimada (V); Queda estimada (%); Comparação do trecho |
| Ligação efetiva | Fases utilizadas; Neutro utilizado; Origem da corrente e tensão; Corrente da ligação (A); Tensão da ligação (V) |
| Trecho e valores elétricos | Comprimento de ida (m); R por condutor (Ω/km); X por condutor (Ω/km); Fator de deslocamento cos φ |
| Cabo e condições declaradas | Material do cabo de referência; Seção de referência (mm²); Identificação do cabo de referência; Temperatura do condutor (°C); Frequência dos parâmetros (Hz); Disposição dos condutores |
| Fonte e hipótese | Fonte dos parâmetros; Revisão da fonte; Justificativa de X zero; Hipótese do modelo; Justificativa da hipótese |
| Critério opcional | Limite declarado do trecho (%); Referência do limite; Justificativa do limite no trecho |
| Rastreabilidade e escopo | Modelo; Fonte da fórmula; Aviso de escopo |

As entradas efetivas vêm da entrada imutável que acompanha cada estimativa do
motor. Não são recuperadas de um rascunho, da corrente de referência histórica
ou de uma declaração cuja composição mudou. Os rótulos de estado, comparação
e orientação são compartilhados pela tela e pelo CSV.

## Formato e proteção das células

UTF-8 com BOM, separador ponto e vírgula, cabeçalho único e linhas retangulares.
Campos numéricos têm vírgula decimal, sem unidade no conteúdo, sem passagem por
float e sem arredondamento adicional. A unidade está no cabeçalho. O cálculo e
a comparação com o limite já foram feitos pelo motor antes da exportação.
Para preservar todos os dígitos ao abrir em uma planilha que limita precisão,
importe as colunas como texto.

O arquivo reutiliza o escritor CSV e a proteção de células já existentes.
Textos iniciados por `=`, `+`, `-`, `@`, tabulação ou quebra de linha recebem
apóstrofo. Isso também mantém uma temperatura negativa como texto protegido,
por exemplo `'-10`. Aspas, ponto e vírgula e quebras internas são escapados pelo
escritor CSV, sem remover o conteúdo declarado.

## Aceitação e validação

| Requisito | Evidência automatizada |
| --- | --- |
| Mesma avaliação da tela | AppTest inspeciona o arquivo real entregue e compara com a avaliação passada ao exportador |
| Valor completo, unidade e metadados | Teste de conteúdo confere as entradas efetivas, fontes, modelo e precisão decimal |
| Pendências e revisão | Sem plano, percurso, parâmetros e assinaturas atuais: números vazios e orientação |
| Comparação opcional e aplicabilidade | Ausência de limite, dentro/acima e valor bruto maior que 100% |
| Circuitos ausentes | Linha própria com identificação, estado e sem valores aplicados |
| Sem recálculo ou dependência do contexto decimal | Funções do motor bloqueadas durante exportação; contexto externo com precisão reduzida e trap de inexatidão |
| CSV seguro e reprodutível | BOM, cabeçalho, células escapadas, prefixos protegidos, ordem canônica e bytes repetíveis |
| Regressões | Quatro exportadores históricos preservados e download oculto quando os dados residenciais estão desatualizados |

Na beta, os downloads com seis circuitos pendentes e com um circuito calculado
foram conferidos: BOM UTF-8, 33 colunas, seis linhas, precisão completa, entradas
efetivas e números vazios nas pendências. Um rascunho não salvo produziu CSV
idêntico byte a byte ao arquivo anterior, preservando as entradas salvas.

Permanecem no roteiro remoto: remover o percurso e conferir a linha pendente;
alterar um ambiente sem regenerar e conferir o desaparecimento do novo botão;
conferir o download e a abertura em celular real, tela estreita e teclado.
Esses casos têm cobertura automatizada quando indicada na matriz acima,
mas não foram registrados como QA remoto do novo download.

PDF de queda, Ledger completo em arquivo, gráficos, queda acumulada e topologias
adicionais ficam para entregas próprias. Nenhum dado normativo foi acrescentado.
