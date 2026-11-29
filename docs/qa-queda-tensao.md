# Teste dirigido da queda de tensão por trecho

A interface foi integrada no PR #82. O histórico abaixo separa os testes em
computador, o retorno no Chrome do celular e as verificações ainda pendentes.
Use somente dados fictícios e guarde o JSON antes de substituir um projeto de teste.

## Confirmação do ajuste no celular — 29/11/2026

O usuário confirmou que a correção funcionou ao repetir o teste no Chrome do
celular, depois da orientação para atualizar a página e conferir a seção
**Ver memória e valores completos** e o resumo com quatro casas decimais.
Esse é um aceite relatado pelo usuário para o problema visual apresentado
nas capturas de 24/11; não é uma nova inspeção remota feita pelo agente.

O ajuste foi integrado pelo [PR #90](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/90),
no commit `fa66f83e10960f8b4d99b93f31f95262130a59f8`.
A [CI após integração](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/45323852128)
foi aprovada. Permanecem preservados o resultado integral do motor, a
comparação antes de arredondar e os contratos de CSV, PDF e JSON.

O usuário não informou modelo do aparelho, versão do Chrome ou resolução CSS
nesta confirmação. Não há novo aceite específico sobre o funcionamento de
todos os controles, a leitura integral da memória ou os arquivos em aplicativos
externos. Esses pontos não são considerados aprovados por inferência.

| Item | Situação atual |
| --- | --- |
| Problema de leitura relatado no Chrome do celular | Correção confirmada pelo usuário |
| Download de PDF e CSV próprios | Arquivos recebidos e conteúdo conferido em 24/11 |
| Abertura em leitor PDF e planilha externos | Aguardando confirmação do usuário |
| Jornada de teclado do painel | Registrada em 21/11; não equivale a auditoria completa |
| Acessibilidade completa e demais jornadas/telas | Pendentes |

## Retorno no Chrome do celular — 24/11/2026

O usuário enviou o CSV e o PDF próprios e informou teste no Chrome de celular.
O CSV recebido tem 2712 bytes, seis circuitos e 33 colunas. CIR-ILU-01 está
calculado com `0,6181818181818181818181818182` V e
`0,2809917355371900826446280992`%; os outros cinco estão pendentes, sem números
inventados. O PDF recebido tem oito páginas A4 e 63459 bytes; contém os mesmos
valores, parâmetros e memória. Foi conferida visualmente a página de entradas.
A abertura dos dois arquivos em aplicativos externos pelo usuário não foi
confirmada; não confundir o envio com comprovação da leitura externa.

Três capturas do Chrome no celular mostram valores com muitas casas decimais,
corrente e colunas cortadas, fórmulas longas e o código interno
`calculado_sem_comparacao`. Isso registra problema de apresentação; os números
visíveis coincidem com os arquivos verificados. Modelo do aparelho, resolução
CSS e versão do navegador não foram informados. As imagens pessoais não devem
ser incorporadas ao repositório.

### Ajuste integrado no PR #90

- Resumo com quatro casas decimais, aviso de aproximação e comparação original
  preservada; números pequenos não nulos não aparecem como zero.
- Memória integral consultável em seção própria, com entradas e resultados
  empilhados, fórmulas com quebra e rótulo amigável para o estado conhecido.
- Precisão integral do motor, CSV e PDF preservada; nenhuma regra de cálculo
  ou entrada persistida alterada.

Os testes AppTest conferem resumo, valores completos e decisões opostas para
dois limites que parecem iguais no resumo. Validação local: 86 testes específicos aprovados; suíte completa com 1870
aprovados e 24 ignorados, além de Black, Ruff, MyPy e MkDocs strict aprovados.
O retorno de 24/11 documenta o problema original. O ajuste foi integrado e o
retorno de 29/11 registra a confirmação do usuário sobre a correção. Planilha e leitor PDF externos
e auditoria completa de acessibilidade continuam pendentes.

## Complemento de uso — execução remota em 21/11/2026

Base documental integrada pelo PR #88: `4603697817d6ce8af2b740c4ddd4bfb9470fb110`.
Sessão nova no Chrome remoto, área visível de 1363 × 936, somente exemplo
residencial e parâmetros fictícios da rodada anterior.

### Jornada pelo teclado no painel

Após carregar o exemplo e gerar os resultados com o ponteiro, o foco estava
no link Circuitos e fases. A partir daí, foram usados Tab, Enter, espaço,
setas e digitação para alcançar e abrir Comprimentos, salvar 50 m, definir
F1 + F2 para CIR-ILU-01, salvar o plano, abrir Queda de tensão, preencher e
salvar os parâmetros sintéticos e alcançar os dois downloads.

A seleção pesquisável foi operada digitando a opção, usando seta e Enter.
Tab atravessou ajudas, campos, tabelas e botões sem aprisionar o foco nessa
jornada. A reexecução após salvar parâmetros retornou o foco à área web;
o próximo Tab alcançou Material do cabo, exigindo passar novamente pelos
campos para chegar aos downloads. Isso deve permanecer no acompanhamento de
usabilidade, sem ser confundido com auditoria completa de acessibilidade.

| Verificação | Resultado observado |
| --- | --- |
| CSV acionado por Enter | Download real de 2715 bytes; seis registros, 33 colunas, CIR-ILU-01 calculado e demais pendentes |
| PDF acionado por Enter | Download real de 63464 bytes, oito páginas; texto extraído preserva os decimais completos |
| CSV após remover percurso | 2258 bytes; CIR-ILU-01 pendente, valores de queda vazios e orientação para informar o percurso |
| Alteração de ambiente | Área da Sala de estar alterada de 14 para 15 m² e salva; painel passou a Desatualizados e ambos os downloads ficaram ausentes |
| Regeneração | Downloads reapareceram; CSV idêntico byte a byte ao anterior e texto técnico do PDF idêntico, coerente com o resultado atual |

A entrada de 15 m² manteve a previsão de iluminação do exemplo; o teste de
invalidação verifica a ocultação antes de regenerar, sem pressupor que toda
mudança de área altere numericamente a previsão. O percurso foi restaurado
para 50 m antes de editar o ambiente. A edição de ambiente e a regeneração
usaram o ponteiro; a jornada de teclado descrita acima termina nos downloads.

Os arquivos foram conferidos com parser CSV e pypdf; a ocultação foi
conferida na árvore acessível completa e registrada em captura de tela.
Não houve alteração no código do produto.

SHA-256 dos arquivos desta rodada:

- CSV por teclado e após regeneração: `50cf738f94b0ba739dcdb55bce955d14e051dc566f88eefaf845435a51783a44`.
- CSV sem percurso: `56127ef0749b7f414f284cb1a000b5bf4c47db7b29a0d4f4e4ee5432c29ce679`.
- PDF por teclado: `99f71c8107cc4d776cf9fd3e2ba595b3589b7909ece8f7e6372f7f2addf842b7`.
- PDF após regeneração: `298e8beb907fc53259956c6a442ccd1d1103bffbb7f041f5cab618901fbaffbb`.

Continuam pendentes celular real, tela estreita, aplicativos externos de PDF
e planilha, e auditoria completa de acessibilidade e das demais jornadas.
Os registros anteriores preservam as pendências existentes em cada data;
este complemento encerra somente os casos explicitamente executados aqui.

## PDF próprio — execução remota em 21/11/2026

Implementação integrada pelo [PR #87](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/87),
na base `d75a9e6165d2e0e5c3d2d9604b8da34971e69215`.
[CI após integração aprovada](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/44848071847).
Beta: `https://eletrocopilot-beta.streamlit.app/circuits`.
O botão próprio apareceu numa nova sessão Chrome remota, sem reinício da aplicação.
Esta rodada não mediu a área visível nem utilizou celular real.

Foi carregado o exemplo residencial e gerados os resultados. Para `CIR-ILU-01`,
foram salvos F1 + F2 sem neutro, 50 m de ida, cobre, R = 2 Ω/km, X = 1 Ω/km,
seção de referência 10 mm², 70 °C, 60 Hz, cos φ = 1 e a hipótese confirmada.
Identificação, disposição, fonte, revisão e justificativa foram exclusivamente
sintéticas, conforme o roteiro. Nenhum limite foi declarado; os demais circuitos
ficaram sem ligação.

| Verificação | Resultado observado |
| --- | --- |
| Todos os circuitos pendentes | PDF de 45318 bytes, duas páginas, seis pendências e resultados indisponíveis, sem memória inventada |
| Um trecho calculado | PDF de 63464 bytes, oito páginas, um calculado e cinco pendentes |
| Precisão PDF/tela/CSV | Mesmos textos completos: `0,6181818181818181818181818182` V e `0,2809917355371900826446280992`% |
| Entradas efetivas | PDF e CSV conferem 220 V, 50 m, R = 2 Ω/km e X = 1 Ω/km; referências e hipótese aparecem no PDF |
| Rascunho não salvo | Alterar R para 299 sem salvar manteve tabela e PDF; os dois PDFs foram idênticos byte a byte e no texto extraído; formulário restaurado para 2 |
| Remoção de percurso | Novo PDF de 45361 bytes e duas páginas: orientação para informar o percurso, sem o valor antigo ou memória calculada |
| Leitura e paginação | PDFs baixados pelos botões reais, abertos por pypdf e renderizados por Poppler; 12 páginas distintas inspecionadas, A4, rodapés numerados e sem cortes ou sobreposições observados |
| Símbolos e decimais | Página de entradas conferida em maior resolução; φ, Ω, mm², °C, acentos e decimais completos legíveis |

SHA-256 dos PDFs baixados:

- Pendente: `38886b5fbac26517806b2c86c9864707529a771fab5ad0ab51c1320fbbda4bfa`.
- Calculado e rascunho: `ed0960a143097c0e56ee72d5fb202fc404af254a60f9609cebc4fc79f4a2ca5f`.
- Sem percurso: `6253903540c89e8955a394193c3175c1a5612f47ae38880ab863fd38caf94c8d`.

Continuam pendentes celular real, tela estreita, percurso completo por teclado,
abertura em aplicativo de leitura PDF do usuário e planilha externa, e teste
remoto dos novos downloads após alterar ambiente sem regenerar. O download CSV
após remover percurso também não foi executado nesta rodada. Poppler e pypdf
não substituem esses testes de uso. Não houve mudança no código do produto.

## CSV próprio — execução remota em 20/11/2026

Base integrada pelo [PR #84](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/84):
`226eb7ac0f3b64ce71a31d92ca30fdf207afa57f`.
[CI após integração aprovada](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/44665616440).
Beta: `https://eletrocopilot-beta.streamlit.app/circuits`.
Chrome remoto, área visível de 1363 × 936; dados exclusivamente fictícios.

Antes do reinício, o painel ainda apresentava a versão sem o botão CSV,
embora os logs indicassem atualização do código. Após autorização específica
para interromper temporariamente os usuários, a beta foi reiniciada pelo painel
normal do Streamlit. O botão e a legenda da versão integrada passaram a aparecer.
Esse registro não determina a causa da versão antiga nem garante atualização
automática nas próximas publicações.

Foi carregado o exemplo residencial numa sessão de teste. Para `CIR-ILU-01`,
foram declarados F1 + F2 sem neutro, 50 m de ida e os parâmetros sintéticos do
roteiro abaixo. Nenhum limite foi declarado. Os demais circuitos ficaram sem ligação.

| Verificação | Resultado observado |
| --- | --- |
| Download com todos pendentes | Arquivo de 2247 bytes; BOM UTF-8, 33 colunas e seis circuitos; estado pendente e números vazios |
| Download com um cálculo | Arquivo de 2712 bytes; mesmo cabeçalho e seis circuitos; um calculado e cinco pendentes |
| Precisão tela/CSV | `0,6181818181818181818181818182` V e `0,2809917355371900826446280992`%; igualdade textual integral |
| Entradas efetivas | CSV confere 220 V, 50 m, R = 2 Ω/km e X = 1 Ω/km |
| Rascunho não salvo | R foi alterado no formulário sem salvar; novo CSV idêntico byte a byte ao calculado, sem aplicar o rascunho |
| Estado após download | Tabela calculada e dados da sessão preservados; campo R restaurado para 2 no formulário |

Os arquivos foram baixados pelo controle real da página e lidos com parser CSV;
foram conferidos cabeçalho, número de registros, pendências, entradas e decimais.
Isso não comprova a abertura ou a precisão numérica em um aplicativo de planilhas.

Não executados nesta rodada do novo CSV: celular real, tela estreita, navegação
completa pelo teclado, abertura em planilha, download após remover percurso e
ocultação do novo botão após alterar ambiente sem regenerar. Os testes de
remoção/invalidação da interface anterior estão no registro de 19/11 e a matriz
automatizada do CSV está no [contrato do arquivo](csv-queda-tensao.md).
Nenhum desses registros substitui as verificações remotas ainda pendentes.

## Execução remota em 19/11/2026

Beta: `https://eletrocopilot-beta.streamlit.app/`.
Base integrada: `b074bc8dd26f480a745524d3614bd874cc1ad60c`.
Navegador de teste: Chrome, área visível de 1363 × 936. A beta estava em
repouso por inatividade e foi reativada pelo controle normal da página.
Foi usada uma sessão de teste nova, exclusivamente com dados fictícios.

| Verificação remota | Resultado observado |
| --- | --- |
| Formulário novo | Sem valores elétricos presumidos; hipótese inicialmente desmarcada |
| Salvar sem confirmar hipótese | Bloqueado, sem estimativa para o circuito |
| Caso sintético abaixo, com ligação F1 + F2 | 220 V; corrente 3,090909… A; queda 0,618181… V e 0,280991…%; demais circuitos pendentes |
| Limite ausente | Calculado sem comparação |
| Critério sintético 99% / 0,0001% | Dentro / acima do limite declarado do trecho |
| R igual a NaN | Rejeitado; entradas salvas e estimativa anterior preservadas |
| X igual a zero | Rejeitado sem justificativa; aceito após justificar |
| R igual a 1e12 no caso sintético | Valor bruto fora da aplicabilidade, sem truncar a porcentagem em 100% |
| Remover / restaurar percurso | Pendente sem número / cálculo restabelecido |
| Remover / restaurar plano | Pendente sem corrente antiga / cálculo restabelecido |
| Trocar circuito no editor | Campos vazios e hipótese desmarcada no circuito sem parâmetros |
| Adicionar ambiente fictício | Resultados desatualizados e painel oculto antes de regenerar |
| Regenerar após mudar composição | Plano exige revisão; parâmetros antigos visíveis para consulta, formulário vazio e hipótese desmarcada |
| Exportar, importar e exportar JSON | Objetos completos idênticos; schema 1.6; percurso, parâmetros e plano preservados; sem resultados derivados |
| Backup antes de substituir | Preservou seis ambientes e parâmetros do projeto modificado |
| Regenerar após restaurar JSON | Cinco ambientes originais; mesma estimativa do circuito restaurado |
| Quatro CSVs baixados | Idênticos byte a byte ao exportador local validado com o JSON baixado; cabeçalhos sem novas colunas de queda |
| Memorial PDF baixado | Arquivo PDF válido e texto legível; identificação e aviso preservados; sem a nova memória ou resultado de queda |

Os CSVs tinham respectivamente 736, 1852, 601 e 6680 bytes; o PDF tinha
76086 bytes. A memória na tela apresentou hipótese, origem da corrente e
tensão, parâmetros, condições, fontes e quatro passos do motor.

### Ajuste identificado e limitações do registro

O erro de formulário exibia detalhes internos do Pydantic. O PR #83 substituiu
esse texto por orientações sobre preenchimento e faixas permitidas, mantendo
as validações e a preservação dos dados salvos. Após reiniciar a beta com
autorização do usuário, a nova mensagem foi conferida com entrada NaN: a
orientação apareceu e os detalhes internos deixaram de ser exibidos.

O navegador permaneceu em 1363 × 936; a tentativa de zoom não alterou a largura
efetiva. Portanto, não foi validado o comportamento em celular ou tela estreita.
Teclado completo, remoção de parâmetros pelo formulário e outros casos da
matriz automatizada não foram registrados como QA remoto manual nesta execução.
Esses pontos continuam no roteiro abaixo, sem presumir aprovação.

## Roteiro reproduzível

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
