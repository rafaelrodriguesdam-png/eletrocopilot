# Fase 24UX-1b ? Reorganiza??o Streamlit multip?gina

## Objetivo

Reorganizar a interface Streamlit em uma arquitetura multip?gina,
reduzindo a concentra??o do fluxo vis?vel em uma ?nica tela e
estabelecendo separa??o expl?cita entre trabalho principal,
resultados, revis?o t?cnica e conte?do avan?ado de auditoria.

A subfase preserva o motor t?cnico existente. Nenhuma regra el?trica,
regra normativa ou c?lculo de engenharia foi movido para a camada de
apresenta??o.

## Base

A implementa??o parte das Fases 24UX-0 e 24UX-1a.

A 24UX-0 identificou como hip?tese principal de UX a concentra??o de
arquitetura da informa??o, estado e renderiza??o no frontend existente.

A 24UX-1a iniciou a decomposi??o segura do estado de sess?o sem alterar
o comportamento funcional.

A 24UX-1b utiliza essa base para introduzir navega??o multip?gina no
Streamlit antes de qualquer decis?o sobre migra??o de framework.

## Navega??o implementada

A aplica??o passa a utilizar `st.navigation` e `st.Page`, com p?ginas
file-backed e navega??o controlada pelo shell Streamlit.

As ?reas dispon?veis s?o:

1. Vis?o geral;
2. Projeto;
3. Ambientes e cargas;
4. Circuitos e fases;
5. Resultados;
6. Revis?o t?cnica;
7. Relat?rios e exporta??o;
8. Avan?ado / Auditoria.

Os arquivos em `presentation/streamlit/pages/` s?o adaptadores finos.
Eles n?o implementam regras el?tricas e n?o importam Streamlit
diretamente.

O uso direto de Streamlit permanece concentrado em:

- `presentation/streamlit/app.py`;
- `presentation/streamlit/navigation.py`.

## Compatibilidade da Vis?o geral

A p?gina `Vis?o geral` mant?m deliberadamente o fluxo legado completo
como rota de compatibilidade durante esta etapa.

Essa decis?o permite:

- preservar jornadas existentes;
- manter regress?es hist?ricas protegidas;
- comparar o fluxo anterior com a reorganiza??o multip?gina;
- evitar uma migra??o big-bang;
- adiar decis?es de consolida??o visual para as pr?ximas subfases.

A exist?ncia da rota legada n?o significa que a arquitetura anterior
tenha sido escolhida como solu??o final.

## Projeto

A p?gina `Projeto` concentra dados gerais do projeto e sistema de
alimenta??o.

Tamb?m mant?m as opera??es de arquivo e demonstra??o relacionadas ao
projeto edit?vel:

- importa??o JSON;
- exporta??o JSON;
- carregamento do exemplo residencial.

A persist?ncia JSON continua representando entradas edit?veis. Resultados
derivados n?o passam a ser persistidos como nova fonte de verdade.

## Ambientes e cargas

A p?gina `Ambientes e cargas` utiliza os fluxos e estados existentes para
cadastro e edi??o.

A reorganiza??o n?o altera:

- regras de valida??o do dom?nio;
- c?lculos;
- cole??o de ambientes;
- contratos de edi??o;
- comportamento de rerun.

## Resultados

A p?gina `Resultados` concentra execu??o e leitura dos resultados
derivados do projeto atual.

Resultados desatualizados continuam sendo identificados pela assinatura
determin?stica das entradas.

N?o h? reutiliza??o silenciosa de resultados stale.

## Circuitos e fases

A p?gina `Circuitos e fases` mant?m a associa??o de fases como opera??o
manual.

A interface deixa expl?cito que n?o:

- escolhe fases automaticamente;
- recomenda balanceamento;
- classifica balanceamento;
- aplica percentual normativo de desequil?brio.

Planos parciais permanecem expl?citos e circuitos sem associa??o
continuam identificados.

A sugest?o autom?tica permanece reservada para a Fase 24E.

## Revis?o t?cnica

A p?gina `Revis?o t?cnica` foi consolidada para focar nos achados
estruturados da revis?o do escopo implementado.

Ela mant?m:

- resumo dos achados;
- filtros;
- estados da revis?o;
- severidades;
- fontes;
- evid?ncias;
- hip?teses e limites;
- depend?ncias bloqueantes.

Conte?do operacional de auditoria n?o permanece duplicado nessa p?gina.

A revis?o n?o representa certifica??o, aprova??o profissional ou
declara??o de conformidade completa com a NBR 5410.

## Avan?ado / Auditoria

A p?gina `Avan?ado / Auditoria` passa a concentrar informa??es t?cnicas
de rastreabilidade que n?o precisam ocupar o caminho principal de uso.

Ela re?ne:

- estado t?cnico p?s-24C;
- estado de freshness;
- fingerprints;
- digests;
- rastreabilidade do ruleset;
- identifica??o t?cnica do projeto;
- fontes controladas;
- marco hist?rico de governan?a.

Fingerprints e digests s?o identificadores de rastreabilidade.
Eles n?o representam certifica??o nem conformidade normativa.

O estado t?cnico necess?rio ? reconstru?do a partir das entradas e
resultados oficiais existentes, sem criar nova persist?ncia derivada em
`session_state`.

## Relat?rios e exporta??o

A p?gina `Relat?rios e exporta??o` concentra os entreg?veis derivados.

O JSON do projeto permanece dispon?vel independentemente da exist?ncia
de resultados atuais porque representa dados edit?veis de entrada.

CSV e documentos Markdown derivados somente s?o disponibilizados quando
os resultados correspondem ?s entradas atuais.

Quando o projeto ? alterado ap?s a ?ltima gera??o:

- o JSON continua dispon?vel;
- CSV derivado ? bloqueado;
- memorial derivado ? bloqueado;
- lista de materiais derivada ? bloqueada;
- relat?rio consolidado derivado ? bloqueado.

## Independ?ncia entre p?ginas

As p?ginas funcionais n?o dependem de uma ordem obrigat?ria de visita.

Em especial:

- Revis?o n?o exige visitar Circuitos anteriormente;
- Auditoria n?o exige visitar Circuitos anteriormente;
- Relat?rios n?o executa novamente o fluxo t?cnico;
- Auditoria n?o chama a p?gina Revis?o;
- Auditoria n?o chama a p?gina Circuitos.

A reconstru??o necess?ria utiliza fronteiras t?cnicas existentes e
determin?sticas.

## Estado e persist?ncia

A reorganiza??o n?o introduz nova fonte de verdade derivada em
`st.session_state`.

Continuam preservados:

- assinatura determin?stica dos resultados;
- plano manual de liga??es;
- identifica??o de plano desatualizado;
- fingerprints existentes;
- digests existentes;
- contratos JSON versionados.

N?o foi criado fingerprint ou digest paralelo para atender ? navega??o.

## Testes

A subfase adiciona cobertura AppTest espec?fica para:

- navega??o multip?gina;
- abertura independente das p?ginas;
- Projeto;
- Ambientes e cargas;
- Resultados;
- Circuitos e fases;
- Revis?o t?cnica;
- Relat?rios e exporta??o;
- Avan?ado / Auditoria;
- bloqueio de sa?das derivadas quando stale;
- disponibilidade do JSON edit?vel;
- reconstru??o da auditoria sem visita pr?via a Circuitos;
- separa??o entre Revis?o e Auditoria;
- preserva??o da rastreabilidade das correntes;
- freshness reproduz?vel na ?rea de Auditoria.

Regress?es hist?ricas foram ajustadas somente onde a arquitetura da
informa??o mudou deliberadamente. A informa??o t?cnica n?o foi removida;
foi reposicionada.

## Valida??o

Ao final da implementa??o foram executados com sucesso:

- testes focais da 24UX-1b;
- MyPy em `src` e `tests`;
- Ruff completo;
- Black em modo check;
- su?te Pytest completa;
- MkDocs com `--strict`;
- `git diff --check`.

A su?te completa permaneceu verde ap?s a consolida??o de Revis?o e
Auditoria.

## Invariantes arquiteturais

A 24UX-1b preserva:

- motor de engenharia determin?stico;
- dom?nio independente da interface;
- aus?ncia de c?lculo el?trico na apresenta??o;
- aus?ncia de regra normativa implementada na UI;
- nenhuma alega??o de conformidade completa com a NBR 5410;
- nenhuma recomenda??o autom?tica de fase;
- nenhum balanceamento autom?tico;
- nenhum limiar percentual de desequil?brio;
- nenhuma classifica??o normativa de balanceamento;
- persist?ncia JSON baseada em entradas;
- tratamento expl?cito de resultados stale;
- tratamento expl?cito de planos parciais;
- aus?ncia de nova persist?ncia derivada;
- aus?ncia de fingerprint ou digest paralelo.

## Decis?o sobre framework

A 24UX-1b n?o decide pela migra??o para NiceGUI e n?o remove Streamlit.

A estrat?gia permanece incremental:

1. reorganizar Streamlit;
2. medir a interface reorganizada;
3. executar um spike pequeno e controlado de NiceGUI;
4. comparar as alternativas;
5. registrar a decis?o em ADR;
6. consolidar a alternativa escolhida.

Isso evita escolher outro framework apenas por percep??o visual.

## Limite da subfase

N?o fazem parte da 24UX-1b:

- redesign visual amplo;
- migra??o completa de framework;
- NiceGUI em produ??o;
- altera??o do motor t?cnico;
- novas regras de engenharia;
- sugest?o autom?tica de balanceamento;
- crit?rios percentuais de desequil?brio;
- classifica??o de qualidade do balanceamento.

## Pr?xima etapa

A pr?xima subfase ? a **24UX-2 ? valida??o mensur?vel da interface
Streamlit reorganizada e gate de decis?o**.

A 24UX-2 deve comparar o fluxo reorganizado com o baseline definido na
24UX-0 antes do spike controlado de NiceGUI previsto para a 24UX-3.
