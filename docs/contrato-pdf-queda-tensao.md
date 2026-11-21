# Contrato — memorial/PDF de queda por trecho

Contrato aprovado pelo usuário e integrado no PR #86. A implementação está
integrada no PR #87; QA remoto em computador registrado em 21/11/2026.
Base: `main` em `36ae22648747f0ccc79e68a0427f418beceb6538`, após o PR #85.
O cálculo, a interface e o CSV de queda já estão integrados. Este documento
especifica a saída própria. O download próprio está disponível na beta e foi testado em computador.

## Entrega e acesso

Criar **Baixar memorial de queda dos trechos PDF** no painel
**Queda de tensão do trecho — modelo acadêmico**, em **Circuitos e fases**.
Arquivo: `memorial-queda-tensao-trechos.pdf`; MIME `application/pdf`.
É um documento do conjunto de circuitos atuais, independente do circuito
selecionado para consultar a memória na tela.

O botão deve respeitar o mesmo bloqueio de resultados residenciais desatualizados
do painel. Deve permitir baixar um registro de pendências quando nenhum circuito
estiver calculado, desde que existam circuitos atuais. Sem circuitos, não há botão.
O clique não deve solicitar nova execução do motor ou alterar dados da sessão.
Não criar nesta entrega um segundo ponto de acesso em Relatórios e exportação.

## Conteúdo e origem dos dados

| Ordem | Seção obrigatória | Origem |
| --- | --- | --- |
| 1 | Título, nome do projeto e aviso acadêmico | Identificação textual atual e aviso fixo de escopo |
| 2 | Hipóteses e limites do modelo | Contrato atual de dois condutores, sem novos critérios |
| 3 | Resumo dos circuitos atuais | Identificação, situação, orientação, queda em V e %, comparação do trecho |
| 4 | Memória de cada circuito com estimativa | Entrada efetiva imutável e Ledger que acompanham o resultado |
| 5 | Parâmetros de circuitos ausentes, quando houver | Identificações órfãs sinalizadas na avaliação atual |
| 6 | Limitações e referências | Fontes registradas nos resultados e passos; sem copiar tabelas normativas |

Ordenar circuitos e identificações órfãs pelo identificador. Preservar a ordem
original dos passos de cada Ledger. As seções condicionais vazias não precisam
aparecer. O aviso principal deve aparecer mesmo num documento só de pendências.

A memória de cada circuito com estimativa deve conter:

- identificação, situação e motivo; versão do modelo; hipótese e justificativa;
- origem da corrente e tensão conforme ligação manual atual, fases e neutro;
- corrente em A, tensão em V e comprimento de ida em m;
- R e X por condutor em Ω/km, cos φ, material, seção e identificação do cabo
  de referência, temperatura, frequência e disposição declaradas;
- fonte e revisão dos parâmetros e justificativa de X zero, quando aplicável;
- queda em V e %, comparação e, quando declarado, limite, referência e
  justificativa do critério para o trecho;
- todos os passos disponíveis do Ledger: título, justificativa técnica,
  expressão e variáveis da fórmula, entradas nomeadas, valores, unidades e
  descrições, resultado, observações e referências das regras aplicadas,
  incluindo código, fonte, título, versão, edição e justificativa disponíveis.

Valores opcionais ausentes devem ser apresentados como **Não informado** ou
**Não se aplica**, conforme o significado do campo, sem completar dados.
A ausência de limite deve dizer **Sem comparação (limite não declarado)**.
Os códigos técnicos podem ficar na memória detalhada; os rótulos de situação e
orientação devem ser os mesmos da tela e do CSV.

## Estados sem estimativa e fora da aplicabilidade

| Situação | Tratamento obrigatório |
| --- | --- |
| Pendente ou requer revisão, sem resultado | Resumo com orientação; queda como **Não disponível**; sem tabela de entradas efetivas nem Ledger inventado |
| Ligação fora do modelo, sem resultado | Mesmo tratamento de ausência; explicitar a restrição, sem usar corrente histórica |
| Fora da aplicabilidade, com resultado bruto | Incluir valores e memória originais, destacando **Fora da aplicabilidade**; não truncar percentual em 100% |
| Parâmetros de circuito ausente | Seção separada com identificador e necessidade de revisão; sem parâmetros aplicados ou números |
| Todos pendentes | Documento válido de pendências, sem estimativas numéricas substitutas |

Não mostrar tensão final negativa nem inferir queda a montante igual a zero.
Não exibir um resultado antigo quando o plano, percurso ou composição exigirem
revisão. O documento não deve incluir rascunhos ainda não salvos.

## Precisão, apresentação e impressão

Usar vírgula decimal e unidades explícitas. Preservar os dígitos retornados pelo
motor, com conversão direta de `Decimal` para texto fixo, sem `float`, operações
aritméticas, arredondamento adicional ou mudança no contexto decimal global.
A comparação com o limite vem do resultado pronto; o renderizador não compara.
Quebras visuais podem distribuir um valor longo, mas não remover dígitos, inserir
reticências ou mudar o valor na extração de texto do PDF.

PDF A4 vertical, margens de impressão, texto selecionável, fontes com acentos e
símbolos usados pelo modelo, numeração de páginas e aviso curto em todas elas.
Usar resumo estreito e blocos verticais por circuito, evitando uma tabela de
33 colunas. Repetir cabeçalhos em tabelas multipágina. Textos longos e passos
devem quebrar entre páginas, sem corte, sobreposição ou fonte reduzida até ficar
ilegível. A memória pode começar em nova página quando isso melhorar a leitura.

O conteúdo técnico deve ser estável para a mesma avaliação. Não exigir igualdade
binária do PDF: metadados do formato podem variar. Não imprimir UUIDs e horários
automáticos do Ledger como identificação da revisão do projeto. O documento é
uma fotografia dos dados atuais, sem atribuir uma certificação ao seu horário.

## Fronteiras de implementação

A orquestração de apresentação deve reutilizar **a mesma avaliação pronta** da
tabela e do CSV, produzindo uma entrada imutável de relatório. Essa entrada leva
a identificação textual do projeto, os resultados por circuito e as pendências
já determinadas; não leva formulários, sessão Streamlit ou projeto bruto para
que o renderizador reconstrua cálculos.

O modelo do documento e o renderizador devem ficar em infraestrutura de
relatórios, sem importar Streamlit ou módulos de apresentação. A apresentação
pode depender desse modelo e fazer a conversão. Dados efetivos vêm de
`resultado.entrada`; a memória vem de `resultado.ledger`. Rótulos compartilhados
não devem ser importados pela infraestrutura a partir de apresentação; a
conversão na borda pode fornecê-los como texto ao modelo do relatório.

Reusar ReportLab e fontes já disponíveis. O PDF geral existente tem título,
metadados e enquadramento próprios; não presumir que chamá-lo com outro texto
produzirá corretamente este documento. Eventual reaproveitamento deve preservar
seu contrato e evitar uma refatoração ampla. Não adicionar dependência de
sistema ou serviço externo para gerar o arquivo.

Pode haver uma representação textual intermediária para testes e composição,
mas ela não cria outro download nesta entrega. Renderizar em memória e entregar
bytes; não persistir resultados em JSON, banco, arquivo de projeto ou cache.

## Segurança e escopo técnico

Tratar nome do projeto, identificação do cabo, justificativas e fontes como
texto. Não interpretar HTML, Markdown, imagens ou comandos fornecidos nesses
campos; não buscar URLs, arquivos ou recursos externos durante a renderização.
Não criar links ativos a partir de texto arbitrário informado pelo usuário.
Escapar conteúdo antes de passá-lo ao mecanismo de marcação do ReportLab.

Falha de geração deve usar a política central de erro seguro, preservar entradas
e não oferecer arquivo parcial nem bytes de uma avaliação anterior. Não expor
mensagens internas, caminhos ou dados em logs; aplicar a política existente.

Aviso principal obrigatório:

> Estimativa acadêmica somente do trecho quadro–carga equivalente. Não representa
> queda acumulada da instalação, conformidade com a NBR 5410 ou seleção final de cabo.

Os valores de cabo são referências declaradas para R e X. Não os apresentar
como dimensionamento aprovado. Trifásico, harmônicos, neutro compartilhado,
paralelismo, condutores diferentes, cargas distribuídas, proteções, queda
acumulada e seleção automática de seção permanecem fora da entrega.

## Matriz de aceitação para a futura implementação

| ID | Critério | Evidência exigida |
| --- | --- | --- |
| PDF-Q01 | Mesma avaliação da tela e do CSV | AppTest espiona avaliação e arquivo entregue; motor bloqueado durante composição e renderização |
| PDF-Q02 | Conteúdo completo e precisão | Extração de texto confere identificação, valores decimais integrais, entradas efetivas, fontes, hipótese e todos os passos |
| PDF-Q03 | Pendências e revisão | Casos sem plano, percurso ou parâmetros e assinaturas desatualizadas; sem zero nem valores históricos |
| PDF-Q04 | Limite opcional e comparação | Ausente, dentro/acima e perto do limite; texto acompanha o resultado pronto, sem nova comparação |
| PDF-Q05 | Aplicabilidade | Resultado bruto acima de 100% preservado e destacado; ausência de tensão final inferida |
| PDF-Q06 | Órfãos e ordem | Seção separada, ordem canônica, nenhum parâmetro órfão tratado como aplicado |
| PDF-Q07 | Integridade e rascunho | Alterar rascunho não altera conteúdo técnico; JSON continua somente entradas; sessão preservada após download |
| PDF-Q08 | Atualidade | Antes de regenerar entradas residenciais alteradas, botão oculto; após regenerar, plano/parâmetros antigos tratados pelo fluxo atual |
| PDF-Q09 | Texto seguro | Sentinelas com marcação, URLs, aspas, caracteres especiais e caminhos aparecem como texto, sem recursos externos ou links arbitrários |
| PDF-Q10 | Falha controlada | Erro injetado gera orientação segura, preserva estado e não reutiliza arquivo anterior |
| PDF-Q11 | Paginação e leitura | Inspeção visual de PDF curto, só pendências e documento longo; fontes, acentos, símbolos, decimais longos, cabeçalhos e rodapés legíveis |
| PDF-Q12 | Regressões | PDF/memorial geral, quatro CSVs históricos, CSV de queda e JSON mantêm seus contratos |

QA remoto deve usar somente dados fictícios. Conferir download, abertura e
correspondência com a tabela na beta em computador e celular real. Testar tela
estreita e foco/acionamento pelo teclado. Registrar tamanho de tela, leitor PDF,
resultados e limitações sem marcar cenários não executados como aprovados.

## Sequência e aprovação

1. Revisar e aprovar este contrato; sua publicação não implementa o recurso.
2. Implementar entrada imutável, composição e renderização com os testes da matriz.
3. Integrar o botão e validar segurança, atualidade e regressões.
4. Inspecionar PDFs renderizados e executar as verificações de qualidade do projeto.
5. Publicar e integrar sob autorização específica; executar QA remoto e registrar
   separadamente o que depender de celular ou de validação externa.

Alterações no memorial geral e novas regras elétricas exigem outro contrato.
As pendências de QA do CSV registradas em [QA de queda](qa-queda-tensao.md)
continuam abertas; este contrato não as encerra nem as toma como aprovação.

## Implementação integrada e validação

O modelo imutável está em `infrastructure/reports/voltage_drop_document.py`;
a projeção da avaliação pronta está em `presentation/streamlit/voltage_drop_document.py`;
o renderizador está em `infrastructure/reports/voltage_drop_pdf.py`. O botão
compartilha a avaliação da tabela e do CSV. A geração fica em memória e falhas
removem o download desta renderização, mantendo a tabela e as entradas salvas.

A matriz automatizada está em `tests/unit/presentation/test_voltage_drop_pdf.py`,
com extração real por `pypdf`, incluído apenas no grupo de desenvolvimento.
Não há nova dependência Python de produção. Um subconjunto redistribuível de
DejaVu Sans (13,6 kB), com a licença, fornece o glifo φ incorporado no PDF;
o restante usa Vera distribuída com ReportLab. O teste exige que a fonte do
glifo esteja incorporada para evitar dependência de substituição pelo leitor.
O teste de rascunho compara o texto dos PDFs
e o JSON das entradas antes/depois. PDFs sintéticos de cálculo, pendências e
paginação longa foram gerados para inspeção visual local.

O [QA remoto em computador](qa-queda-tensao.md) conferiu o novo botão e PDFs
baixados com pendências, cálculo, rascunho e remoção de percurso. A extração
confere os valores com tela e CSV; os arquivos foram renderizados e inspecionados.
Abertura em aplicativo PDF do usuário, celular real, tela estreita, teclado
completo e demais casos remotos apontados no registro continuam pendentes.
Esta rodada não encerra as pendências do CSV.

Validação local desta entrega: 19 testes específicos aprovados. Foram
inspecionadas as 14 páginas dos PDFs sintéticos (8 do caso calculado, 2 de
pendências e 4 de texto longo), com conferência adicional do glifo φ e das
coordenadas de texto dentro das páginas. O pacote wheel foi construído e usado
para gerar um PDF com a fonte e a licença presentes, sem depender da árvore fonte.
