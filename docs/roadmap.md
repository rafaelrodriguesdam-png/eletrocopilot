# Roadmap

## Atualização em 29/11/2026

A correção de leitura da queda de tensão no celular foi integrada no
[PR #90](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/90),
commit `fa66f83e10960f8b4d99b93f31f95262130a59f8`, com CI aprovada após
integração. O usuário confirmou que funcionou no Chrome do celular.
O resumo usa quatro casas decimais e a seção **Ver memória e valores completos**
preserva os dados integrais; os limites continuam comparados antes de arredondar.

A jornada do painel pelo teclado, o CSV após remover percurso e a ocultação
dos downloads ao alterar um ambiente foram registrados no PR #89.
O [registro de QA](qa-queda-tensao.md) distingue cada evidência e seus limites.

Próximos passos desta etapa:

1. Confirmar abertura e leitura dos arquivos próprios em aplicativo PDF e planilha
   externos; o envio dos arquivos não comprova essa leitura.
2. Manter a auditoria completa de acessibilidade e as demais jornadas/telas como
   pendentes; o aceite do ajuste visual não encerra essas verificações.
3. Consolidar os resultados disponíveis e especificar a próxima evolução das
   entradas técnicas, com dados e critérios de aceite antes de implementar.

A queda por trecho, seu CSV e seu PDF já foram implementados. Queda acumulada,
trifásico, seleção final de seção e proteções permanecem fases futuras.
As seções datadas abaixo preservam o histórico e as pendências de cada rodada.

## Próxima entrega técnica — contrato aprovado

Preparar a [entrada de queda a montante](contrato-entrada-queda-montante.md):
um valor externo informado em volts, com fonte, revisão, data e vínculo ao
contexto atual do circuito. A ausência permanece desconhecida; não é zero.

O contrato foi aprovado pelo usuário para publicação. A primeira implementação futura limita-se
a cadastro, validação, persistência e consulta. Não soma quedas nem altera o
cálculo atual. Essa preparação antecede um contrato específico de cálculo
acumulado, com hipóteses e critérios de aceite próprios. Não há nova função
correspondente na beta nesta atualização documental.

## Atualização de queda de tensão em 20/11/2026

O núcleo, a vinculação ao plano atual e a persistência JSON 1.6 foram integrados
nos PRs #79, #80 e #81. A interface por circuito, com formulário, resultados e
memória de cálculo, foi integrada no #82. O #83 melhorou as mensagens e
registrou o QA remoto em computador.
O [contrato](contrato-queda-tensao.md) registra os limites e a separação das entregas.

O [CSV próprio de queda](csv-queda-tensao.md) foi integrado no PR #84, no commit
`226eb7ac0f3b64ce71a31d92ca30fdf207afa57f`. A
[CI após integração](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/44665616440)
passou. O download foi validado na beta em computador após reinicialização
autorizada em 20/11/2026, com pendências, estimativa calculada e rascunho não salvo.
O [registro de QA](qa-queda-tensao.md) separa os resultados das verificações restantes.

O [memorial/PDF próprio](contrato-pdf-queda-tensao.md) foi integrado no PR #87,
no commit `d75a9e6165d2e0e5c3d2d9604b8da34971e69215`, com CI aprovada após
integração. Em 21/11/2026, o botão e o download foram validados no beta em
computador: pendências, trecho calculado, rascunho não salvo e remoção de
percurso. Os valores completos coincidiram entre tela, PDF e CSV; a paginação
dos arquivos baixados foi inspecionada. Evidências e limites estão no
[registro de QA](qa-queda-tensao.md).

Próximos passos:

1. Validar PDF e CSV em celular real, tela estreita e percurso completo pelo teclado.
2. Conferir abertura em leitor PDF e planilha externos, além da ocultação dos
   novos downloads após alterar ambiente sem regenerar e do CSV após remover percurso.
3. Registrar os resultados restantes antes de encerrar a revisão de usabilidade
   dessas saídas; depois especificar a próxima evolução das entradas técnicas.

Queda acumulada, trifásico e seleção automática de seção continuam futuros.
As seções datadas abaixo preservam o histórico anterior.

## Estado atual em 11/11/2026

- **Importação JSON (EC-08).** A beta oferece confirmação, cancelamento e
  backup ao substituir um projeto existente.
  [Registro de encerramento](encerramento-ec08.md)
- **Exportação CSV.** O painel exibe quatro downloads em duas linhas no
  computador. Os arquivos das duas páginas foram comparados byte a byte.
  No celular testado, o usuário confirmou que todos baixaram e abriram.
  [PR #70](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/70)
- **Validação automatizada.** A CI da `main` no commit `e72dd8f` aprovou
  1.590 testes e as verificações de qualidade.
  [CI #206](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/42728262338)
- **Proteção da branch principal (EC-07).** O repositório está privado e
  a proteção técnica da `main` permanece pendente. O GitHub retornou
  restrição do plano atual na consulta de rulesets em 11/11/2026.
- **Revisão normativa (G7).** O aceite acadêmico permite continuar o MVP.
  O parecer profissional permanece pendente para eventual uso profissional.
  [Matriz normativa](matriz-normativa.md)

## Próximas etapas propostas

| Ordem | Etapa | Entrega |
| --- | --- | --- |
| 1 | Consolidar o estado atual | Atualizar a documentação e registrar a situação da proteção da `main`. |
| 2 | Revisar a beta | Conferir os fluxos além do CSV em celular, avaliar acessibilidade e coletar feedback com dados fictícios. |
| 3 | Gerar PDF preliminar | Baixar o memorial com resultados atualizados, avisos e memória de cálculo em Relatórios e exportação. |
| 4 | Completar as entradas técnicas | Definir dados para evoluir a divisão de circuitos, comprimentos, ligações e pontos de tomada. |
| 5 | Parametrizar condutores | Registrar fontes oficiais ou licenciadas e validar a parametrização antes de selecionar cabos finais. |
| 6 | Implementar verificações e proteções | Tratar queda de tensão, curto-circuito, disjuntores, DR, DPS e coordenação em fases próprias. |
| 7 | Evoluir os entregáveis | Ampliar materiais, quadro de cargas, diagrama unifilar e planta elétrica conforme os dados disponíveis. |
| 8 | Evoluir a plataforma | Avaliar persistência, login, colaboração, orçamento e IA para entrada e explicação. |

As etapas de engenharia dependem dos dados e da revisão técnica de cada fase.
A migração dos testes da Visão geral legada antecede a retirada dessa página.

## Fase 0

Fundacao arquitetural, tooling, dominio inicial, DTOs e primeiro caso de uso.

## Fase 1

Modelo de dominio residencial mais completo e regras estruturais sem calculos
normativos.

## Fase 2

Primeiras regras normativas versionadas, com referencias, hipoteses e testes.

## Fase 2.5

Revisao da previsao de carga, taxonomia de ambientes e preparacao arquitetural
para cargas de uso especifico.

## Fase 3

Entrada e agregacao deterministica de TUE/equipamentos especificos, com ledger e
sem divisao de circuitos.

## Fase 4

Divisao logica inicial de circuitos residenciais, sem dimensionamento de
condutores, protecao ou queda de tensao.

## Fase 5

Corrente aparente por circuito, usando potencia em VA e tensao em V, sem
dimensionar cabos ou protecoes.

## Fase 6

Preparacao dos criterios de instalacao para futuro dimensionamento de
condutores, sem selecionar cabos.

## Fase 7

Dimensionamento preliminar de condutores com politica parametrizada, ledger e
bloqueio da politica padrao quando nao houver dados oficiais/licenciados.

## Fase 8

Estrutura de parametrizacao oficial/licenciada para condutores, incluindo
tabelas, secoes, fatores e mapeamentos, sem embutir dados normativos no codigo
produtivo.

## Fase 8.5

Governanca e carga estruturada de dados normativos de condutores, com
metadados obrigatorios, criterios suportados e bloqueio de uso profissional para
dados demonstrativos.

## Fase 8.6

Registro formal da fonte normativa adotada, protecao de documentos
oficiais/licenciados fora do repositorio e plano de parametrizacao rastreavel
para condutores.

## Fase 9

Testes de integracao do fluxo residencial ja implementado e documentacao de
seguranca basica, sem novas regras de engenharia.

## Fase 10

Memorial de calculo inicial estruturado e rastreavel, usando resultados ja
existentes e Calculation Ledger, sem PDF ou novas regras normativas.

## Fase 10.5

Revisao do memorial Markdown como contrato textual para futuras saidas de PDF e
interface, reforcando avisos, escopo, referencias, ledgers e limitacoes, sem
implementar novas regras de engenharia.

## Fase 10.6

Snapshots e testes de regressao do memorial Markdown para proteger o contrato
textual contra mudancas acidentais, sem novas regras normativas ou novas
funcionalidades de relatorio.

## Fase 11

Lista de materiais inicial e preliminar, baseada em previsao de carga, TUE,
circuitos sugeridos, correntes e bloqueios de condutores, sem cabos finais,
protecao, eletrodutos, PDF ou interface.

## Fase 11.5

Pacote consolidado de relatorios reunindo memorial de calculo inicial e lista
de materiais inicial em uma estrutura unica de saida, sem PDF, interface ou
novas regras de engenharia.

## Fase 11.6

Snapshot e testes de regressao do Markdown consolidado do pacote de relatorios,
protegendo memorial, lista de materiais, avisos, limitacoes, referencias e
bloqueios contra mudancas acidentais.

## Fase 12

Interface Streamlit MVP para cadastrar projeto, ambientes e cargas especificas,
executar o fluxo deterministico existente e visualizar resultados, memoriais,
lista de materiais e relatorio consolidado, sem PDF, IA, banco ou novos calculos.

## Fase 12.5

Revisao de UX e validacoes da interface Streamlit, com mensagens amigaveis,
erros estruturados e reforco de limites do MVP, sem novas regras de engenharia.

## Fase 12.6

Revisao visual e QA da interface Streamlit, com labels amigaveis, textos
acentuados, criterios de condutores em area expansivel e checklist manual de
usabilidade, sem novas regras de engenharia.

## Fase 12.6.1

Correcoes de bugs e legibilidade da interface: validacoes mais efetivas,
cadastro claro de TUE, multiplas cargas especificas por ambiente, formatacao de
numeros e relatorios Markdown em tabelas, sem novas regras de engenharia.

## Fase 12.7

Dados de demonstracao residencial e roteiro de apresentacao para professor,
colegas e integrantes do grupo, com botao de carregamento do exemplo na
interface Streamlit e checklist de demonstracao, sem novas regras de engenharia.

## Fase 12.8

Preparacao de entrega academica local, com guia de instalacao, execucao,
apresentacao, resumo para o grupo e atualizacao do README, sem novas
funcionalidades tecnicas.

## Fase 12.9

Ensaio final e QA da apresentacao local, com checklist operacional, revisao de
clareza dos documentos e validacao manual da interface, sem novas
funcionalidades tecnicas.

## Fase 12.10

Congelamento da entrega academica local como MVP Local Academico v0.1, com nota
de versao, consistencia documental, validacao automatizada e QA rapido da
interface, sem novas funcionalidades tecnicas.

## Fase 13

Preparacao para GitHub privado, com auditoria de arquivos rastreados,
documentacao de seguranca do repositorio, `.gitattributes` e orientacao de
colaboracao futura, sem push, deploy ou novas funcionalidades.

## Fase 13.1

Revisao pre-push para GitHub privado, com checklist final, auditoria de arquivos
rastreados e plano de publicacao privada futura, sem remoto, push, deploy ou
novas funcionalidades.

## Fase 13.2

Criacao manual do repositorio privado no GitHub e primeiro push controlado,
mantendo o projeto privado e sem deploy online.

## Fase 13.3

Revisao pos-push do GitHub privado, com documentacao do estado remoto, fluxo
futuro de trabalho e nova auditoria local de arquivos sensiveis, sem adicionar
colaboradores, configurar deploy ou publicar release.

## Fase 13.4

Guia de colaboracao privada para futuros integrantes do grupo, com fluxo de
branches, regras de seguranca, orientacao para pessoas tecnicas e nao tecnicas,
sem adicionar colaboradores, configurar deploy ou criar novas funcionalidades.

## Fase 13.5

Governanca de adicao de colaboradores, com perfis de acesso, checklist de
convite, politica de revisao, remocao manual de acesso e alternativas para
pessoas leigas ajudarem sem GitHub, sem alterar permissoes ou adicionar pessoas.

## Fase 13.6

Templates de issues e Pull Requests para padronizar bugs, sugestoes, mudancas de
documentacao e revisoes futuras, reforcando testes, escopo e seguranca, sem
adicionar colaboradores, configurar deploy ou criar novas funcionalidades.

## Fase 13.7

Protecao operacional da `main` e fluxo de Pull Request, com checklist antes de
merge, classificacao de mudancas por risco e recomendacoes manuais de branch
protection, sem adicionar colaboradores, configurar GitHub Actions, fazer push
ou criar novas funcionalidades.

## Fase 13.8

Triagem e priorizacao de backlog/issues futuras, com categorias, prioridades,
criterios de classificacao, exemplos de issues e sequencia recomendada de
proximas fases, sem adicionar colaboradores, configurar GitHub Actions, fazer
push ou criar novas funcionalidades.

## Fase 14

Edicao e remocao de ambientes e cargas especificas/TUE na interface Streamlit,
atuando apenas sobre dados de entrada em `session_state`, sem alterar motor de
engenharia, calculos, regras normativas, PDF, IA, banco ou deploy.

## Fase 15

Exportacao e importacao local em JSON dos dados de entrada da interface
Streamlit, com schema versionado, validacao forte e rejeicao de campos
desconhecidos, sem banco de dados, novos calculos ou alteracao do motor de
engenharia.

## Fase 15.0.1

GitHub Actions minimo para rodar Black, Ruff, MyPy, Pytest e MkDocs em `push`
e `pull_request` para `main`, apenas como validacao automatica, sem deploy,
artefatos, secrets ou alteracao funcional.

## Fase 15.1

Blindagem da importacao JSON local com modelos Pydantic v2 na borda externa,
rejeitando schema invalido, tipos incorretos e campos extras antes de converter
para os modelos internos da interface, sem alterar motor de engenharia ou
calculos.

## Fase 15.2

QA pesado do JSON local, cobrindo arquivos vazios, JSON malformado, UTF-8
invalido, tipos estruturais errados, campos extras, valores invalidos,
preservacao do `session_state` e importacao valida apos falha, sem criar
funcionalidade nova ou alterar o motor de engenharia.

## Fase 15.3

Registro de decisoes arquiteturais em ADRs curtos, cobrindo Streamlit local,
motor deterministico, bloqueio de condutores sem dados oficiais/licenciados,
JSON antes de banco, Pydantic na borda do JSON, GitHub Actions minimo e limite
de conformidade completa com a NBR 5410, sem alterar codigo de producao.

## Fase 16

Exportacao CSV simples dos dados tabulares ja calculados e exibidos pela
interface Streamlit, incluindo quadro de cargas, circuitos, correntes e lista
preliminar de materiais, sem alterar JSON, Pydantic, motor de engenharia ou
calculos eletricos. A lista de materiais continua preliminar; orcamento,
planta visual e pontos editaveis ficam para fases futuras separadas.

## Fase 17

Graficos simples no Streamlit para visualizar potencia por ambiente,
distribuicao por tipo de carga, corrente por circuito e potencia por circuito,
usando apenas dados ja calculados e exibidos. A fase nao altera JSON, Pydantic,
CSV, motor de engenharia ou calculos eletricos.

## Fase 18

Melhorias de UX e modo apresentacao na interface Streamlit, com tela inicial
mais clara, roteiro de demonstracao, avisos de escopo preliminar, organizacao
de JSON/CSV em secoes expansiveis e orientacao de leitura dos resultados, sem
alterar motor de engenharia, JSON, Pydantic, CSV ou calculos eletricos.

## Fase 18.1a

Correcao do fluxo de multiplas TUEs/cargas especificas na interface Streamlit,
permitindo adicionar varias cargas a um ambiente existente, editar, cancelar
edicao, remover e adicionar novamente sem criar novo ambiente, com contador
derivado da lista real e testes de regressao via AppTest.

## Fase 18.1b

Clareza e seguranca do modo de edicao da interface Streamlit, com uma unica
fonte de verdade no `session_state`, banners explicitos para ambiente e
carga/TUE, botao `Salvar alteracoes`, cancelamento claro e bloqueio de acoes
conflitantes enquanto ha edicao ativa, sem alterar motor de engenharia.

## Fase 18.1c

Organizacao inicial da interface Streamlit, separando exemplos e demonstracao em
area recolhida, exigindo confirmacao antes de substituir dados existentes e
usando `st.toast` para sucessos simples, sem alterar motor de engenharia, JSON,
CSV, graficos ou calculos eletricos.

## Fase 18.2

QA ampliado da interface Streamlit, com jornadas completas via AppTest,
regressoes de `session_state`, validacoes, JSON, CSV, graficos, exemplo
residencial e documentacao de smoke test manual, sem alterar motor de
engenharia, calculos ou comportamento visual.

## Fase 18.2.1

Automacao segura do fluxo Git local com `scripts/git-flow.ps1`, oferecendo
acoes de verificar, finalizar e integrar com confirmacoes explicitas, validacao
completa, fast-forward obrigatorio e testes em repositorios temporarios, sem
alterar motor, calculos ou interface.

## Fase 18.2.1a

Simplificacao das confirmacoes do fluxo Git local, reduzindo `finalizar` para
uma confirmacao antes de add/commit e `integrar` para uma confirmacao antes de
checkout/pull/merge/push, aceitando `S`, `SIM` e `CONFIRMAR` sem diferenciar
maiusculas, minusculas ou espacos externos.

## Fase 18.3

Navegacao operacional da interface Streamlit com resumo compacto, estados vazios
uteis e controle de resultados desatualizados por assinatura deterministica das
entradas, bloqueando exibicao de graficos, CSV e relatorios antigos ate nova
geracao, sem alterar motor de engenharia, calculos, JSON, CSV ou graficos.

## Fase 19

Refinamento textual e estrutural dos documentos Markdown: memorial descritivo,
levantamento preliminar de pontos/cargas/circuitos e relatorio consolidado, com
formatacao brasileira, pluralizacao, avisos centralizados e ECOP-* concentrado
no apendice de rastreabilidade, sem PDF, novas regras normativas ou alteracao
do motor de engenharia.

## Fase 20

Preparacao para beta remota privada no Streamlit Community Cloud, com revisao de
entrypoint, dependencias, portabilidade, seguranca, aviso visual de beta,
roteiro de testadores, modelo de feedback e checklist de deploy manual, sem
executar deploy ou criar novas funcionalidades eletricas.

## Fase 20.1

Correcao de encoding do estado `Nao gerados` e ajuste do titulo visivel da beta
para `EletroCopilot - MVP academico`, sem alterar motor, calculos, JSON ou CSV.

## Fase 21

Governanca do desenvolvimento assistido por IA, com `AGENTS.md`, adaptador
`CLAUDE.md`, OpenSpec em modo piloto, loops supervisionados, portao de aprovacao
humana e testes leves de consistencia, sem alterar comportamento do produto.

## Fase 22A

Auditoria AppSec somente leitura da beta privada, classificando achados
confirmados, riscos potenciais, melhorias defensivas, itens nao aplicaveis e
itens nao verificaveis localmente, sem ataque remoto e sem alteracao de produto.

## Fase 22B.1

Correcao exclusiva do APPSEC-001, com neutralizacao centralizada de formulas nas
exportacoes CSV por prefixo de apostrofo em celulas textuais perigosas. APPSEC-002
limites de JSON, APPSEC-003 Markdown e APPSEC-004 detalhes de excecao permanecem
pendentes para fases futuras.

## Fase 22B.2

Correcao exclusiva do APPSEC-002, com limites operacionais centralizados para
importacao JSON local: tamanho de arquivo, numero de ambientes, cargas por
ambiente, cargas totais, comprimento de texto e profundidade estrutural. A fase
mantem importacao atomica, mensagens controladas e `schema_version` 1.0, sem
alterar motor de engenharia, calculos, CSV, Markdown ou regras normativas.
APPSEC-003 Markdown e APPSEC-004 detalhes de excecao permanecem pendentes.

## Fase 22B.3

Correcao exclusiva do APPSEC-003, com protecao centralizada de textos fornecidos
pelo usuario nos relatorios Markdown. A mitigacao cobre memorial, levantamento
preliminar e relatorio consolidado, preservando a estrutura Markdown interna e
mantendo dominio, DTOs, JSON, CSV, interface, motor e calculos inalterados.
A microcorrecao 22B.3b substituiu a estrategia de barra invertida, reprovada
em validacao remota, por codigo inline aplicado somente aos tokens `http(s)://`,
`www.` e e-mails. A revisao humana exigiu segmentar o texto antes do escape
Markdown para preservar `_`, `*`, `#`, `~`, `&`, `+` e crases internas. A fase
tem prova local de DOM e clique no Streamlit, mas APPSEC-003 ainda depende de
nova validacao remota antes de ser considerado totalmente mitigado. APPSEC-004
detalhes de excecao e auditoria de dependencias permanecem pendentes.

## Fase 22B.4

Correcao exclusiva do APPSEC-004, com politica central de apresentacao segura de
erros inesperados na interface Streamlit. Falhas inesperadas em geracao,
importacao/exportacao JSON, preparacao de CSV e exibicao dos relatorios Markdown
agora mostram mensagens seguras, preservam estado e registram logs internos com
operation ID e `details_suppressed=true`, sem registrar `logger.exception`,
`exc_info`, `str(exc)`, traceback, caminhos locais, tipos de excecao, mensagem
original ou dados fornecidos pelo usuario. Validacoes esperadas continuam
especificas.

## Fase 22B.4a

Registro documental da validacao remota da APPSEC-004, realizada em 15/07/2026
em aplicacao publica temporaria e isolada no Streamlit Community Cloud. A
operacao `generate_results` foi testada com excecao sentinela ficticia contendo
token, caminhos Windows/Linux, conteudo confidencial ficticio e tipo
`RuntimeError`. A interface exibiu somente a mensagem segura e os logs remotos
registraram apenas `operation=generate_results` e `details_suppressed=true`.
Nao houve exposicao dos dados sentinela. A aplicacao, o repositorio publico e a
pasta local temporarios foram excluidos apos a validacao. APPSEC-004 foi
totalmente mitigado para as fronteiras de apresentacao protegidas e para a
politica central de logging validada, sem afirmar seguranca completa do sistema.

## Fase 22C.1

Auditoria somente leitura de dependencias e inventario operacional da beta
privada, com `pip-audit` isolado, separacao entre dependencias de producao e
desenvolvimento, inspecao de higiene de segredos, inventario do repositorio e
checklists humanos para GitHub e Streamlit Cloud. A fase nao atualizou
dependencias, nao alterou `pyproject.toml`, nao alterou `uv.lock`, nao alterou
codigo, testes, CI, Streamlit, JSON, CSV, calculos nem a geracao, renderizacao
ou protecao dos relatorios Markdown do produto, e registrou achados para
tratamento futuro.

## Fase 22C.2a.1

Correcao controlada exclusiva do `DEP-001`, atualizando somente o Black de
25.12.0 para 26.3.1 com pin exato em `pyproject.toml`, lockfile direcionado,
baseline antes/depois, comparacao de pacotes, nova auditoria `pip-audit` e
documentacao OpenSpec. Pytest permaneceu em 8.4.2, `SECURITY.md` nao foi criado,
dependencias de producao permaneceram inalteradas e nao houve alteracao em
codigo de produto, testes, CI, Streamlit, JSON, CSV, calculos ou relatorios
Markdown do produto.

## Fase 22C.2a.2

Correcao controlada exclusiva do `DEP-002`, atualizando somente o Pytest de
8.4.2 para 9.0.3 com pin exato em `pyproject.toml`, lockfile direcionado,
baseline antes/depois, comparacao dos conjuntos de producao e completo, nova
auditoria `pip-audit` e documentacao OpenSpec. Os 595 testes e a cobertura de
93% passaram sem alterar testes, codigo, CI ou configuracao. Black permaneceu
em 26.3.1, `pytest-cov` permaneceu em 6.3.0, dependencias de producao ficaram
inalteradas e os quatro scans posteriores reportaram zero vulnerabilidades nas
dependencias representadas.

## Fase 22C.2b

Criacao documental de uma politica de seguranca em `SECURITY.md`, com versoes
suportadas, comunicacao privada de vulnerabilidades, limites para evidencias e
testes, processo interno de tratamento e ausencia explicita de garantias
comerciais ou juridicas. `OPS-GH-001` foi enderecado documentalmente pela Fase
22C.2b; a integracao do `SECURITY.md` na `main` e o portao de oficializacao da
politica. Nao houve alteracao de produto ou nova auditoria tecnica.

## Fase 22C.2c

Elevacao controlada do requisito minimo do Streamlit de `1.36` para `1.54.0`,
mantendo o limite `<2.0` e a versao resolvida `1.59.0`. O lockfile mudou somente
o especificador do requisito direto; as 85 entradas e todas as versoes de
pacotes permaneceram iguais. A fase nao alterou codigo, testes, CI, interface,
calculos ou comportamento do produto e nao representa correcao de
vulnerabilidade.

## Fase 22C.3

Hardening controlado do GitHub Actions para reduzir variacao silenciosa no CI.
As tres Actions foram pinadas pelos SHAs completos observados no CI #69 e
o uv foi fixado em 0.12.3 com verificacao explicita da versao instalada.
A fase nao altera dependencias Python, codigo de produto ou engenharia eletrica.
Runner hospedado, versao patch do Python e modernizacao futura das Actions
permanecem fora do escopo; nao ha afirmacao de reproducibilidade total do CI.

## Fase 22C.4

Remoção controlada de matplotlib, reportlab e sqlalchemy, sem uso identificado
no produto atual. O lockfile preserva os registros dos pacotes mantidos e remove
somente dependências que deixaram de ser necessárias. A validação exige ambiente
Python 3.13 novo e os checks do projeto. Detalhes em [Fase 22C.4](fase-22c4.md).

## Fase 23C

Endurecimento das fronteiras numericas externas com politica operacional
compartilhada para `Decimal`, rejeicao antecipada de expoentes e magnitudes
inseguras, intervalo unico de temperatura e rejeicao de booleano em
`CargaDTO.quantidade`. A fase preserva strings numericas canonicas, round-trip
JSON, enums textuais e importacao atomica, sem alterar calculos eletricos,
politicas normativas, dependencias ou schema JSON.

## Fase 23C.1

Correcao bloqueante complementar da Fase 23C, com teto operacional inclusivo
de `1_000_000` unidades por carga, aplicado uniformemente no JSON, DTO,
entidade, flow e widget. O teto foi validado com a maior potencia unitaria
aceita, relatorios, CSV e graficos, e nao representa limite eletrico ou
normativo. O marcador parcial de entradas decimais inseguras foi substituido
por SHA-256 incremental, e a assinatura passou a registrar validade explicita
para impedir que qualquer entrada insegura seja classificada como atualizada.
O schema JSON permanece `1.0`, sem mudanca de dependencias ou calculos.

## Fase 23D

Registro documental do contrato matemático vigente no ADR 0008. A fase define
`Decimal` como tipo canônico das grandezas físicas, preserva unidades por Value
Object, separa precisão intermediária de arredondamento visual, restringe
`float` a adaptadores necessários e estabelece a evolução esperada do
Calculation Ledger. O levantamento registra o contexto Decimal implícito, os
arredondamentos atuais e as decisões ainda pendentes sem alterar código,
cálculos, testes, dependências ou regras normativas.

## Fase 23E

Piloto controlado de testes baseados em propriedades com Hypothesis como
dependência exclusiva de desenvolvimento. Três propriedades exploram a
invariância da agregação de cargas específicas, o round-trip da serialização
determinística do exportador JSON e a finitude de um fluxo representativo. As
estratégias reutilizam a política de
segurança numérica, têm estruturas e exemplos moderados e não representam
limites elétricos ou normativos. Os testes tradicionais permanecem como base da
suíte e nenhum arquivo de produção foi alterado.

## Fase 23F

Contrato documental de versionamento, proveniencia e reprodutibilidade. A fase
mapeia o JSON e as politicas atuais, define o futuro `RulesetManifest`, separa
`calculation_fingerprint` de `report_file_hash`, especifica canonicalizacao de
`Decimal`, evolucao do schema JSON, invalidacao de cache e proveniencia no
Calculation Ledger. Nenhum mecanismo foi implementado e nenhum comportamento
do produto foi alterado.

## Fase 23G

Bancada versionada com oito casos de referencia independentes para entradas,
formulas, resultados esperados, Ledgers, referencias e fronteiras selecionadas.
As derivacoes foram revisadas internamente e os casos estao em
`human_reviewed`, sem certificacao ou validacao normativa oficial. O estado
`approved_as_project_reference_case` permanece distinto e nao foi usado. Os
casos poderao ser reutilizados na Fase 23H para testar fingerprints somente
depois que esse mecanismo for implementado.

## Fase 23H

Implementacao controlada do `RulesetManifest`, da proveniencia do motor e dos
fingerprints de calculo. O payload residencial efetivo cobre somente
iluminacao, TUG, cargas especificas, agregacao, divisao logica de circuitos e
corrente aparente. Os oito casos da Fase 23G protegem digests de regressao.
`report_file_hash` existe como funcao pura sobre bytes, sem integracao aos
relatorios atuais. O manifesto permanece `draft`; hashes nao certificam
correcao nem conformidade normativa. Ledger, JSON 1.0, Streamlit, CSV,
relatorios, snapshots e condutores nao foram alterados.

## Fase 23I

JSON Schema publico verificavel em Draft 2020-12, politica de compatibilidade e
migracoes direcionadas entre versoes suportadas. A versao publica permanece
`1.0`, versoes desconhecidas sao rejeitadas e a validacao de compatibilidade
ocorre antes da fronteira Pydantic.

## Fase 23J

Auditoria normativa e correcao da divisao logica de circuitos TUG. O agrupamento
unico `CIR-TUG-01` foi substituido por `CIR-TUG-GER-01` para ambientes gerais e
`CIR-TUG-CS-01` para cozinha, copa, copa-cozinha, area de servico e lavanderia.
A politica efetiva passou para `v0.10`, com RulesetManifest, snapshots, casos de
referencia e fingerprints atualizados. Os circuitos permanecem preliminares,
sem condutores, protecoes, DR ou queda de tensao definitivos.

## Fase 23K-A

Baseline oficial pos-Fase 23J, matriz normativa e de cobertura, registro inicial
do caso residencial Pedro/Rafael e correcao da documentacao que ainda descrevia
repositorio ou beta privados. Fase exclusivamente documental.

## Fase 23K-B

Modelo imutavel de achados normativos, com identificadores estaveis, estados,
severidades, alvos, fontes, evidencias, hipoteses, dependencias bloqueantes e
revisao humana. As colecoes sao ordenadas deterministicamente e o modelo nao
executa regras eletricas nem declara conformidade integral.

## Fase 23K-C

Caso de uso central de revisao deterministica e imutavel. Confere a concordancia
entre pacote, projeto, circuitos, correntes, bloqueios, fingerprint, ruleset e
fontes controladas; produz achados ordenados sem recalcular regras eletricas.

## Fase 23K-D

Presenter e DTOs somente leitura para a revisão normativa, integrados à tela
“Revisar projeto” do Streamlit. A interface apresenta estados, severidades,
fontes, evidências, hipóteses, dependências bloqueantes, ruleset e fingerprint
sem recalcular regras elétricas e sem transformar identificadores em alegação
de conformidade.

## Fase 23K-E

Gate deterministico e imutavel da fundacao, com verificacoes de identidade,
proveniencia, evidencias do motor, Calculation Ledger, pacote de relatorios,
ruleset, achados tecnicos e revisao humana. Naquele checkpoint, o estado
esperado era `requer_revisao_humana`, estabelecendo o ponto formal de parada
para acompanhamento do professor antes da Fase 24A.

## Fase 23K-F

Reconciliação pós-24C do subsistema de revisão e governança. Esta fase de
manutenção preserva o gate pré-24A como registro histórico e separa esse
checkpoint do estado técnico corrente do projeto.

- **23K-F1:** reconciliação histórica da apresentação do gate pré-24A,
  preservando seu resultado e `release_target` — implementada;
- **23K-F2:** leitura técnica atual pós-24C, consumindo capacidades já
  implementadas sem convertê-las em alegações normativas — implementada;
- **23K-F3:** reconciliação final da revisão, documentação e UX, com separação
  entre estado técnico pós-24C, revisão normativa e marco histórico; política
  de revisão humana externa e somente leitura explicitada — implementada;
  reconciliação pós-24C encerrada.

## Fase 24A

Sistema de alimentacao e fases disponiveis, dividido em subfases pequenas:

- **24A-1:** contrato estrutural e imutavel no dominio;
- **24A-2A:** DTO, caso de uso, assinatura e fingerprint;
- **24A-2B:** JSON `1.1`, schema público, preservação do contrato histórico `1.0` e migração dirigida `1.0 → 1.1` sem inferir alimentação;
- **24A-3:** integração visual do sistema de alimentação, exemplo acadêmico e documentação — implementada; próxima evolução: Fase 24B.

A 24A-1 nao altera a corrente existente nem escolhe a ligacao dos circuitos.

## Fase 24B

Ligacao e selecao explicita de fases dos circuitos, dividida em etapas
pequenas e auditaveis:

- **24B-1:** contrato estrutural imutavel de ligacao de circuito;
- **24B-2:** plano deterministico de ligacoes vinculado a identidade da divisao e a topologia da alimentacao, com deteccao de obsolescencia - implementada;
- **24B-3:** estado reproduzivel composto e mecanismo de frescor independente para calculo e plano de ligacoes no core - implementada;
- **24B-4:** interface manual de ligacao dos circuitos, plano parcial em sessao e indicacao de frescor/obsolescencia - implementada;
- **24B-5:** persistência JSON `1.2`, compatibilidade histórica, restauração do plano manual e integração ao fluxo Streamlit - implementada; próxima evolução: Fase 24C.

Nenhuma etapa da 24B calcula corrente conforme a ligacao nem realiza
balanceamento automatico.

## Fase 24C - Concluída

Corrente conforme o tipo de ligacao, dividida em subfases pequenas e auditaveis:

- **24C-1:** resolucao nominal da tensao a partir da ligacao explicita e do sistema de alimentacao, sem calcular corrente - implementada;
- **24C-2:** corrente aparente conforme ligacao explicitamente suportada, com 1F+N e 2F via I = S / U e rejeicao explicita de 3F - implementada;
- **24C-3:** integracao deterministica da corrente ao plano de ligacoes, com planos parciais explicitos, bloqueio de plano obsoleto e ausencia de fallback para o motor historico - implementada;
- **24C-4:** integracao deterministica das correntes conforme o plano ao estado reproduzivel, validando a identidade do fingerprint antes do calculo e preservando o schema existente sem digest redundante das correntes - implementada;
- **24C-5:** integração à apresentação Streamlit, separando explicitamente a corrente histórica da corrente conforme ligação declarada, com rastreabilidade, planos parciais, bloqueio 3F controlado e regressões finais - implementada.

A próxima evolução volta a ser a Fase 24D.

A 24C-1 nao altera o motor de corrente existente. Ligacoes multifase com neutro
permanecem bloqueadas enquanto o modelo nao representar de forma inequivoca
qual tensao a carga utiliza.

## Fase 24D - Concluida

- **24D-1:** agregacao descritiva das correntes ja calculadas por fase,
  conforme plano manual explicito, com preservacao de planos parciais e
  bloqueio de 3F - implementada;
- **24D-2:** metricas descritivas de desequilibrio entre as correntes por fase,
  incluindo minimo, maximo, amplitude, empates e diferencas absolutas entre
  pares, sem percentual, limite normativo ou sugestao automatica - implementada;
- **24D-3:** integracao reproduzivel das metricas ao fluxo tecnico, encadeando
  correntes por ligacao, agregacao por fase e metricas sob o mesmo estado
  reproduzivel, sem novo digest ou recalculo redundante - implementada;
- **24D-4:** apresentacao e interacao para balanceamento manual de fases, com
  correntes por fase, extremos, amplitude, diferencas entre pares, pendencias
  e rastreabilidade, sem recomendacao ou sugestao automatica - implementada;
- **24D-5:** regressoes finais, protecao contra apresentacao de estado
  desatualizado e encerramento da Fase 24D - implementada.

A Fase 24D permanece manual e descritiva. Selecao ou sugestao automatica de
fases permanece reservada para a Fase 24E.

## Fase 24UX - Concluida antes da 24E

Reavaliacao dedicada da experiencia do usuario, arquitetura de informacao e
frontend antes da introducao da sugestao automatica de balanceamento.

A fase deve:

- estabelecer um baseline mensuravel da experiencia atual;
- separar fluxo principal de informacoes avancadas de auditoria;
- prototipar uma reorganizacao multipagina do Streamlit;
- realizar um spike controlado com alternativa Python-first, inicialmente
  NiceGUI;
- comparar as alternativas com as mesmas tarefas e criterios de UX,
  testabilidade, manutencao, deploy e custo de migracao;
- registrar a decisao arquitetural antes de qualquer migracao ampla.

Nenhuma tecnologia de frontend e considerada escolhida antecipadamente.


A estrategia foi refinada apos o baseline estrutural e uma auditoria independente
do snapshot de encerramento da 24D.

Subfases:

- **24UX-0:** baseline de UX, arquitetura, fluxos e criterios - implementada;
- **24UX-1a:** decomposicao inicial do gerenciamento de estado do frontend,
  preservando comportamento e contratos existentes - implementada;
- **24UX-1b:** reorganizacao Streamlit multipagina, com oito areas funcionais, separacao entre Revisao tecnica e Auditoria, freshness explicito e preservacao das fronteiras do motor - implementada;
- **24UX-2:** validacao mensuravel da interface reorganizada e gate de decisao
  - implementada com validacao interna favoravel, gate comparativo aprovado
    com ressalvas e validacao externa adiada;
- **24UX-3:** spike controlado NiceGUI com os mesmos fluxos de referencia,
  concluido como experimento reversivel; NiceGUI mostrou viabilidade tecnica,
  mas a recomendacao e manter o Streamlit multipagina nesta etapa - implementada;
- **24UX-4:** ADR 0010 formalizando Streamlit multipagina como frontend atual, com NiceGUI preservado como alternativa futura e gatilhos de reavaliacao - implementada;
- **24UX-5:** consolidacao documental do Streamlit multipagina, com registro explicito da compatibilidade temporaria da Visao geral legada e da futura migracao dos AppTests - implementada.

A reorganizacao Streamlit foi avaliada primeiro. Em seguida, o spike NiceGUI
pequeno e controlado confirmou a viabilidade tecnica de reaproveitar o motor
sem exigir migracao ampla. A decisao resultante foi formalizada na 24UX-4 pela
ADR 0010.

A 24UX-5 encerrou a fase sem nova migracao ampla de frontend. A remocao
da Visao geral legada foi investigada, mas foi mantida como divida explicita
porque sua retirada exige migracao planejada de uma parcela relevante dos
AppTests historicamente acoplados ao fluxo de pagina unica.

## Fase 24E - Concluída

Sugestão determinística e revisável de balanceamento para circuitos
monofásicos já calculados, preservando o plano manual como referência.

- busca exata até 12 circuitos elegíveis, com resultado ótimo para o objetivo
  declarado;
- heurística determinística acima desse limite, sem alegação de ótima global;
- comparação lexicográfica por corrente máxima, amplitude, soma das diferenças
  entre pares e desempate canônico;
- apresentação somente leitura para revisão humana, sem aplicação automática;
- nenhum resultado derivado é persistido no JSON.

Circuitos trifásicos, condutores, proteções, queda de tensão e alegações
normativas permanecem fora do escopo.

## Fase 24F - Concluída

Aplicação controlada e atômica da sugestão da 24E, sempre sob confirmação
humana. A proposta carrega o digest do estado e do plano de origem; os dois são
revalidados antes de criar um novo plano manual na sessão. Aplicar não altera o
JSON e invalida os resultados anteriores, exigindo uma nova geração normal.

A fase preserva associações fora da proposta, não introduz ligação trifásica e
não acrescenta qualquer seleção de condutor, proteção, queda de tensão ou regra
normativa.

Validação local: 1.343 testes aprovados em 08/09/2026.

## Gate G6 / Fase 24I — Integridade do JSON local

A importação preserva a precisão lexical de tokens decimais JSON e rejeita
chaves duplicadas em qualquer objeto. O export continua serializando grandezas
como texto fixo, e o schema público permanece na versão 1.2. Os limites de
100 ambientes, 100 cargas por ambiente e 500 cargas por projeto também são
aplicados às alterações mantidas em sessão, antes de retornar o estado atualizado.
Os testes de regressão cobrem precisão decimal, duplicatas, limites exatos e
excesso de cada coleção. A CI #140 passou em 07/10/2026: Black, Ruff, MyPy,
1.350 testes e MkDocs estrito. O G6 está validado tecnicamente neste commit.
A revisão normativa profissional da G7 permanece pendente; sua exigência para
continuidade acadêmica foi revista pelo usuário conforme decisão abaixo.
## Preparação normativa — classificação cozinha/serviço

A implementação integrada acrescenta as categorias `cozinha_area_servico` e
`analogo_cozinha_servico`. A categoria análoga é selecionada manualmente pelo
projetista. As duas reutilizam as políticas funcionais existentes; não criam
novos valores numéricos. A cobertura de quantidade e potência de TUG continua
parcial conforme a matriz. Esta preparação ainda requer revisão técnica
qualificada e não declara conformidade integral com a NBR 5410.

## Fase 24J — Regras mínimas de TUG

O motor aplica o critério alternativo de potência quando o conjunto dos
ambientes abrangidos excede seis pontos. O Ledger registra o total considerado
e o critério selecionado. A quantidade segue parcial: o sistema não representa
as duas tomadas de corrente sobre a bancada da pia, que podem estar no mesmo
ponto ou em pontos distintos; não há geometria física no modelo. Esta fase não
declara conformidade integral com a NBR 5410.

### Correção dos pontos previstos da G7

Contrato aprovado em 20/10/2026: total explícito de pontos TUG por ambiente,
justificativa de analogia, JSON 1.4 e política v0.13. As origens declarada e
mínima estimada são distintas; cargas TUG legadas não são convertidas em
pontos físicos. A correção da PR #52 foi incorporada por fast-forward à branch
da PR #51, com autorização explícita. CI #168 aprovada com 1.432 testes;
cenários manuais e aceite acadêmico registrados nas PRs. A PR #51 foi integrada
na `main` em 21/10/2026, no commit `16139c647baab57523c33324cde694a386f55a9a`.

## Fases posteriores

A reconciliação da Fase 24G foi integrada à `main` pela PR #53 em 26/10/2026,
no commit `7e12b01aed05097bafdcf33f0fdb5453ce2390ea`. O objetivo inclui
contribuições fixas, inclusive 2F, e a interface apresenta os totais técnicos
antes/depois. AppTests cobrem confirmação, cancelamento, stale, invalidação e
regeneração. A PR #54 corrigiu os avisos da interface no commit
`5700d8e56513574dc2e50d1e057c934b2d195131`; a CI pós-integração #174 aprovou
1.450 testes e as verificações de qualidade. Detalhes e limites do QA em
[Fase 24G](fase-24g.md).

As próximas etapas estão no início deste documento. A revisão de dependências
sem uso no produto tem contrato próprio na Fase 22C.4.

## Decisão de continuidade acadêmica — 20/10/2026

Por decisão expressa do usuário, o parecer profissional permanece pendente para
eventual uso profissional, sem bloquear o desenvolvimento do protótipo acadêmico.
O aceite acadêmico não aprova a revisão normativa nem declara conformidade integral.
Os bloqueios do motor, as fontes pendentes e as limitações permanecem vigentes.
Publicação e integração em `main` exigem autorização específica.
