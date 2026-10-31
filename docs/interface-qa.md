# Checklist de QA da interface Streamlit

## QA ampliado automatizado

- Rodar `uv run pytest tests/unit/presentation/ -q` antes de revisar mudancas na
  interface.
- Conferir que as jornadas de cadastro manual, exemplo residencial, erros,
  `session_state`, JSON, CSV e graficos continuam passando.
- Rodar `uv run pytest --cov=src/eletrocopilot --cov-report=term-missing` quando
  for util diagnosticar lacunas de cobertura.
- Tratar cobertura como informacao tecnica; ela nao substitui revisao de
  comportamento nem smoke test manual.
- Consultar `docs/qa-interface-ampliado.md` para o roteiro completo.

Este checklist orienta a revisão visual/manual da interface MVP do
EletroCopilot. Ele não substitui testes automatizados nem validação técnica do
projeto elétrico.

## Preparação

- Confirmar que a branch correta está ativa.
- Rodar `uv run streamlit run streamlit_app.py`.
- Abrir `http://127.0.0.1:8501` no mesmo computador.
- Confirmar que a tela inicial abre sem erro.
- Confirmar que `Versao beta para testes` aparece perto do inicio.
- Confirmar que o aviso de usar somente dados ficticios aparece perto do inicio
  e nao fica repetido em varios pontos da tela.
- Confirmar que o endereço local não é tratado como deploy online.
- Confirmar que a toolbar nativa do Streamlit não apresenta o deploy online como
  fluxo principal do MVP.

## Organização inicial

- Confirmar que o aviso técnico preliminar continua visível e permanente.
- Confirmar que `O que este MVP faz` fica disponível em área recolhida.
- Confirmar que o cadastro principal aparece antes da área
  `Exemplos e demonstração`.
- Confirmar que `Exemplos e demonstração` fica separado do cadastro principal e
  recolhido por padrão.
- Abrir `Exemplos e demonstração` e confirmar que contém o modo apresentação, o
  roteiro curto, o botão `Carregar exemplo residencial` e o aviso de
  substituição dos dados atuais.
- Confirmar que o exemplo não carrega automaticamente ao abrir a tela.
- Confirmar que sucessos simples aparecem como notificações pequenas, sem faixa
  verde permanente.
- Confirmar que erros, avisos normativos, JSON inválido, bloqueios de condutores
  e validações continuam fixos e visíveis.

## Cadastro básico

- Preencher nome do projeto.
- Informar tensão padrão válida.
- Confirmar que os critérios de condutores ficam em seção expansível.
- Confirmar que os critérios dizem que são apenas para rastreabilidade.

## Ambientes

- Tentar gerar resultados sem ambiente cadastrado.
- Confirmar que a interface orienta adicionar ao menos um ambiente.
- Confirmar que a tentativa de gerar resultados sem ambiente mostra mensagem
  amigável.
- Cadastrar ambiente com nome, tipo, área e perímetro válidos.
- Confirmar que o ambiente aparece na tabela.
- Selecionar um ambiente cadastrado e clicar em `Editar ambiente selecionado`.
- Confirmar que a interface mostra `Modo edição ativo - Ambiente: <nome>`.
- Confirmar que o formulário entra em modo de edição e mostra os dados atuais.
- Confirmar que o botão principal é `Salvar alterações`.
- Confirmar que existe o botão `Cancelar edição`.
- Confirmar que ações conflitantes ficam temporariamente desabilitadas enquanto
  o ambiente está em edição.
- Alterar nome, tipo, área ou perímetro e salvar.
- Confirmar que o ambiente foi atualizado sem criar duplicata.
- Entrar novamente em edição e clicar em `Cancelar edição`.
- Confirmar que o modo de edição foi encerrado após salvar ou cancelar.
- Selecionar um ambiente cadastrado e clicar em `Remover ambiente selecionado`.
- Confirmar que apenas o ambiente selecionado foi removido.
- Confirmar que as cargas do ambiente removido também saíram da lista.
- Confirmar que labels aparecem como `Sala`, `Área`, `Perímetro` e não como
  identificadores de código.
- Tentar cadastrar ambiente com nome vazio.
- Tentar cadastrar ambiente com área igual a zero.
- Tentar cadastrar ambiente com perímetro igual a zero.
- Confirmar que ambiente inválido não é adicionado.

## Cargas específicas

- Confirmar que o formulário `Adicionar novo ambiente` cadastra somente
  ambientes, sem controle de TUE/carga específica.
- Cadastrar um ambiente válido.
- Confirmar que o ambiente recém-cadastrado aparece em `Ambiente da carga`.
- Usar somente a seção `Adicionar carga específica/TUE a ambiente existente`.
- Preencher nome, tipo, potência, quantidade e tensão.
- Confirmar que `Equipamento específico`, `Potência` e `Tensão` aparecem com
  linguagem legível.
- Confirmar que tensão pode ser omitida quando a opção correspondente for
  desmarcada.
- Informar duas ou mais cargas específicas no mesmo ambiente.
- Confirmar que a tabela mostra a quantidade correta e os nomes resumidos.
- Selecionar uma carga em `Cargas específicas cadastradas`.
- Clicar em `Editar carga selecionada`.
- Confirmar que a interface mostra
  `Modo edição ativo - Carga específica/TUE: <nome>`.
- Confirmar que o ambiente associado aparece como `Ambiente: <nome>`.
- Confirmar que o botão principal é `Salvar alterações`.
- Confirmar que existe o botão `Cancelar edição`.
- Confirmar que ações conflitantes ficam temporariamente desabilitadas enquanto
  a carga está em edição.
- Alterar nome, potência, quantidade ou tensão e salvar.
- Confirmar que a carga foi atualizada sem alterar regras de cálculo.
- Confirmar que a quantidade total de cargas não aumentou após salvar a edição.
- Entrar novamente em edição de carga e clicar em `Cancelar edição`.
- Confirmar que o modo de edição foi encerrado após salvar ou cancelar.
- Selecionar uma carga e clicar em `Remover carga selecionada`.
- Confirmar que apenas a carga selecionada foi removida.
- Confirmar que ambientes sem cargas mostram `Nenhuma`.
- Tentar carga com nome vazio, potência zero, quantidade zero e tensão zero
  quando informada.

## Regressão de múltiplas TUEs

- Cadastrar um ambiente válido.
- Usar `Adicionar carga específica/TUE a ambiente existente`.
- Adicionar a primeira TUE sem criar outro ambiente.
- Confirmar que o contador mostra 1 carga e que a lista mostra o nome correto.
- Adicionar a segunda TUE no mesmo ambiente sem cadastrar novo ambiente.
- Confirmar que o contador mostra 2 cargas e que a lista mostra as duas cargas.
- Adicionar a terceira TUE sem cadastrar novo ambiente.
- Confirmar que o contador mostra 3 cargas e que a lista mostra as três cargas.
- Confirmar que a contagem vem da lista real de cargas, não de campo manual
  independente.
- Editar a segunda TUE.
- Confirmar que apenas a segunda TUE mudou e que a lista continua com três
  itens.
- Iniciar edição de outra TUE, alterar um campo e clicar em
  `Cancelar edição`.
- Confirmar que nenhum dado foi alterado.
- Iniciar edição de ambiente e confirmar que não é possível iniciar edição de
  carga ao mesmo tempo.
- Cancelar a edição de ambiente, iniciar edição de carga e confirmar que não é
  possível iniciar edição de ambiente ao mesmo tempo.
- Remover uma TUE.
- Confirmar que apenas a TUE selecionada foi removida e que a quantidade passou
  para 2.
- Adicionar nova TUE após a remoção.
- Confirmar que a quantidade voltou para 3.
- Gerar resultados e confirmar que as TUEs aparecem na previsão e nos circuitos.
- Conferir que os gráficos continuam abrindo.
- Conferir que os botões CSV continuam disponíveis.
- Exportar JSON, importar o JSON exportado e confirmar que as TUEs foram
  restauradas.

## JSON local

- Confirmar que a área `Arquivo JSON local` fica em expander recolhido.
- Confirmar que a importação JSON continua funcionando e preenche os campos do
  projeto sem traceback.
- Carregar o exemplo residencial.
- Confirmar que `Exportar projeto JSON` fica disponível com dados válidos.
- Baixar `eletrocopilot-projeto.json`.
- Importar o JSON exportado.
- Confirmar que nome do projeto, tensão, ambientes, cargas específicas e
  critérios de condutores foram preenchidos.
- Editar um ambiente importado.
- Remover uma carga importada.
- Gerar resultados depois da importação.
- Tentar importar um JSON malformado.
- Confirmar que a interface mostra mensagem amigável e não exibe traceback cru.
- Confirmar que o arquivo JSON não é apresentado como banco de dados, deploy,
  PDF ou relatório final.

## Exemplo residencial

- Abrir `Exemplos e demonstração`.
- Em projeto sem ambientes, clicar em `Carregar exemplo residencial`.
- Confirmar que ambientes e cargas aparecem, mas resultados não são gerados
  automaticamente.
- Confirmar que o usuário ainda precisa clicar em `Gerar resultados do projeto`.
- Criar ou manter dados próprios e clicar novamente em
  `Carregar exemplo residencial`.
- Confirmar que os dados não são substituídos no primeiro clique.
- Confirmar que aparecem `Confirmar carregamento` e `Cancelar`.
- Clicar em `Cancelar` e confirmar que ambientes, cargas e resultados existentes
  foram preservados.
- Tentar novamente, clicar em `Confirmar carregamento` e confirmar que os dados
  foram substituídos pelo exemplo residencial.
- Confirmar que nenhum estado de confirmação fica pendente após confirmar ou
  cancelar.

## Entradas inválidas

- Testar nome de projeto vazio.
- Testar nome de ambiente vazio.
- Testar potência inválida quando possível.
- Testar quantidade inválida quando possível.
- Confirmar que a interface mostra erro amigável.
- Confirmar que nenhum traceback cru aparece para o usuário.

## Resumo e resultados desatualizados

- Confirmar que `Resumo do projeto` aparece perto do topo da tela.
- Confirmar que o resumo mostra contagem real de ambientes.
- Confirmar que o resumo mostra contagem real de TUE/cargas específicas.
- Confirmar que o estado inicial aparece como `Não gerados`.
- Confirmar que, sem ambientes, a interface orienta cadastrar o primeiro
  ambiente.
- Confirmar que, com ambiente e sem resultados, a interface orienta revisar os
  dados e gerar resultados.
- Gerar resultados e confirmar que o estado muda para `Atualizados`.
- Alterar nome do projeto, tensão, critérios de condutores, ambiente ou TUE.
- Confirmar que o estado muda para `Desatualizados`.
- Confirmar que aparece aviso pedindo nova geração de resultados.
- Confirmar que gráficos, CSV, memorial, materiais e relatório antigos ficam
  ocultos enquanto os resultados estão desatualizados.
- Confirmar que JSON continua disponível porque exporta dados de entrada atuais.
- Gerar resultados novamente e confirmar que as saídas voltam a aparecer como
  atuais.
- Importar JSON válido e confirmar que o estado volta para `Não gerados`.
- Importar JSON inválido e confirmar que estado, resultados e dados atuais foram
  preservados.
- Carregar exemplo residencial e confirmar que resultados antigos foram limpos.
- Cancelar carregamento do exemplo e confirmar que resultados existentes foram
  preservados.

## Resultados

- Clicar em `Gerar resultados do projeto`.
- Conferir cards de potência prevista, circuitos sugeridos e condutores
  pendentes.
- Conferir abas de `Previsão`, `Circuitos`, `Condutores`, `Memorial`,
  `Materiais` e `Relatório`.
- Confirmar que `Não declarada` aparece quando não houver TUE/carga específica.
- Confirmar que correntes aparecem com no máximo duas casas decimais.
- Confirmar que potências usam formato legível, como `2.200 VA`.
- Confirmar que memorial, levantamento preliminar e relatório preliminar usam
  tabelas legíveis.
- Confirmar que o levantamento usa o título
  `Levantamento preliminar de pontos, cargas e circuitos`.
- Confirmar que o relatório usa o título
  `Relatório preliminar do projeto elétrico`.
- Confirmar que condutores bloqueados aparecem como
  `Seção do condutor: não dimensionada`.
- Confirmar que `Não calculada nesta fase mm2` não aparece.
- Confirmar que referências `ECOP-*` ficam concentradas no apêndice de
  rastreabilidade.
- Confirmar que não aparecem textos crus como `tipo=sala`,
  `ausencia_dados_oficiais_licenciados`, `origem_tensao=projeto` ou
  `eletroduto_embutido` nas seções visuais.
- Confirmar que condutores aparecem como pendentes, com explicação técnica do
  bloqueio.
- Repetir a geração de resultados depois de editar/remover ambiente e carga.
- Confirmar que as abas principais continuam abrindo sem erro.

## Limitações visíveis

- Confirmar aviso de que o sistema é um copiloto técnico.
- Confirmar aviso de que não substitui validação profissional.
- Confirmar aviso de que a NBR 5410 completa não está implementada.
- Confirmar que cabos finais não são selecionados.
- Confirmar que disjuntores e queda de tensão não estão implementados.
- Confirmar que não há PDF, IA, banco, login, deploy online, DR, DPS,
  eletrodutos, diagrama unifilar ou planta elétrica.

## Encerramento

- Interromper o servidor local se ele foi iniciado apenas para QA.
- Revisar o diff antes de aceitar alterações de texto.
- Não aceitar alterações visuais que removam avisos de responsabilidade ou
  limitações do MVP.


## Preservação de nomes nos relatórios (EC-04)

- Usar somente dados fictícios. Cadastrar um ambiente `Sala de estar` e uma
  carga `Circuito sugerido (iluminacao)`, com reticências em outro nome de teste.
- Gerar os resultados e abrir os três relatórios na tela de relatórios/exportação.
- Conferir o nome também no contexto e nos passos do Ledger, não apenas na tabela.
- Confirmar que `Sala de estar` não vira `Sala de estár` e que a carga não recebe
  tradução de trechos que pertencem ao nome.
- Usar um nome com link Markdown, URL, pipe e acentos; confirmar texto literal,
  sem link ativo, imagem, coluna extra ou barras extras no texto visível.
- Baixar JSON e CSV: conferir nomes cadastrados e os mesmos valores calculados.
- Os textos livres/mistos são preservados na origem; algumas mensagens antigas
  do Ledger permanecem sem acentos quando o próprio motor fornece texto ASCII.
  Não aplicar corretor genérico para compensar isso. Rótulos de enum e avisos
  internos explicitamente identificados mantêm sua apresentação própria.
- Esta correção não altera cálculos, schema, dependências ou proteção Markdown/CSV.


## Fuso da data de geração (EC-05)

- Gerar um projeto fictício e abrir o relatório consolidado em relatórios/exportação.
- Conferir `Gerado em: DD/MM/AAAA às HH:MM UTC`.
- UTC é o horário de referência da apresentação. O dia pode diferir do calendário
  local brasileiro; o rótulo deve estar sempre visível para evitar ambiguidade.
- Datas técnicas com outro offset conhecido representam o mesmo instante em UTC.
- Se a origem fornecer datetime sem offset conhecido, mostrar
  `(fuso não informado)`, preservando data/hora recebidas sem presumir um fuso.
- Ausência de data permanece `Não informado`. A apresentação exibe minutos sem
  arredondar os segundos.
- Não alterar JSON, assinatura estrutural ou instantes técnicos para mudar a
  apresentação da data. A escolha de fuso local não faz parte desta fase.


## Limite de importação JSON (EC-06)

- Abrir `Carregar projeto JSON local` na visão geral e na página Projeto.
- Conferir o aviso `Limite: 1 MiB (1.048.576 bytes) por arquivo JSON.` antes do envio.
- O componente pode usar o rótulo nativo `1MB`; o aviso em português informa os bytes.
- Importar um JSON fictício pequeno e conferir os dados, sem alterar resultados
  ou plano existentes quando a entrada for rejeitada.
- O teto do arquivo continua 1 MiB. O servidor usa configuração 2 como margem para
  o formulário multipart; isso não autoriza arquivos de 2 MiB na aplicação.
- Verificar teto exato, teto+1, rejeição pré-leitura e pré-parse somente em testes
  locais controlados. Não medir consumo de memória nem realizar upload ofensivo
  no beta. Não presumir proteção completa apenas pelo controle do componente.


## Confirmação de importação JSON (EC-08)

Roteiro para a versão com EC-08; o beta ainda exige integração e implantação
autorizadas. Executar com dados fictícios pequenos nas páginas Visão geral e
Projeto:

1. Em sessão inicial, carregar JSON válido e conferir importação direta.
2. Personalizar somente o nome (sem ambientes), solicitar outro JSON e conferir
   confirmação e orientação sobre backup indisponível quando não exportável.
3. Com ambientes, resultados e plano manual, solicitar outro JSON. Conferir que
   nada mudou; baixar backup e reimportá-lo em outra sessão para conferir entradas
   e plano. O download não deve confirmar. O backup não contém resultados.
4. Cancelar e conferir entradas, plano, resultados e estado de edição.
5. Solicitar novamente; trocar/remover o arquivo e verificar que a confirmação
   antiga desaparece. Alterar nome, critérios ou plano e repetir a checagem.
6. Em edição de ambiente/carga, digitar um rascunho sem salvar e tentar importar:
   exigir salvar/cancelar a edição, preservando o texto. Esta checagem no navegador
   complementa AppTest, que não reproduz os buffers de formulário no cliente.
7. Confirmar explicitamente: conferir novo projeto/plano e ausência de resultados
   anteriores. Alterar um dado e provocar rerun: o JSON antigo não deve reaplicar.
8. Enviar JSON inválido: conferir mensagem segura e preservação do estado.

AppTest cobre transições de estado, identidade de upload e cliques obsoletos,
mas não prova o download no navegador nem substitui QA visual do beta.
