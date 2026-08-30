# Fase 24UX-2 - Validacao mensuravel do Streamlit reorganizado

## Objetivo

A Fase 24UX-2 avalia com evidencias mensuraveis a interface Streamlit
reorganizada na Fase 24UX-1b.

O objetivo nao e provar que Streamlit e o frontend definitivo do
EletroCopilot.

O objetivo e verificar se a reorganizacao multipagina produziu melhora
material suficiente para manter o Streamlit reorganizado como baseline
funcional para a comparacao arquitetural da Fase 24UX-3.

Esta fase:

- nao altera o motor de engenharia;
- nao adiciona regra eletrica;
- nao adiciona regra normativa;
- nao altera persistencia;
- nao escolhe um novo framework;
- nao antecipa a sugestao automatica da Fase 24E.

## Base da avaliacao

A avaliacao parte de tres etapas anteriores:

1. 24UX-0 - baseline de UX, arquitetura, fluxos e criterios;
2. 24UX-1a - decomposicao inicial do gerenciamento de estado;
3. 24UX-1b - reorganizacao Streamlit multipagina.

A 24UX-0 registrou como problemas principais:

- excesso de rolagem;
- dificuldade para localizar funcoes;
- excesso de informacao tecnica no fluxo principal;
- baixa clareza sobre o proximo passo;
- interface visualmente densa;
- concentracao de responsabilidades no frontend.

## Fluxos de referencia

Os mesmos fluxos definidos na 24UX-0 continuam sendo a referencia.

### Fluxo A - cadastro ate resultado

1. criar ou carregar projeto;
2. cadastrar ou carregar ambientes e cargas;
3. gerar resultados;
4. localizar a potencia prevista;
5. identificar o proximo passo.

### Fluxo B - circuitos e balanceamento manual

1. acessar circuitos e fases;
2. declarar manualmente ligacoes;
3. salvar o plano;
4. visualizar correntes por fase;
5. visualizar metricas descritivas;
6. identificar circuitos pendentes;
7. acessar rastreabilidade quando desejado.

### Fluxo C - persistencia local

1. exportar o projeto em JSON;
2. importar novamente;
3. recuperar os dados editaveis;
4. confirmar que resultados derivados nao foram persistidos como entradas.

Nenhum desses fluxos inclui sugestao automatica de fase.

## Inventario estrutural pos-24UX-1b

A medicao realizada no inicio da 24UX-2 encontrou:

| Indicador | Resultado |
| --- | ---: |
| Linhas de app.py | 3480 |
| Linhas de flow.py | 1314 |
| Arquivos com import direto de Streamlit | 2 |
| Paginas funcionais registradas | 8 |
| Tamanho de cada adaptador de pagina | 5 linhas |
| Arquivos de teste de apresentacao | 41 |
| Arquivos relacionados a AppTest | 24 |

Os imports diretos de Streamlit permanecem em:

- `app.py`;
- `navigation.py`.

As oito areas funcionais sao:

1. Visao geral;
2. Projeto;
3. Ambientes e cargas;
4. Circuitos e fases;
5. Resultados;
6. Revisao tecnica;
7. Relatorios e exportacao;
8. Avancado / Auditoria.

A pagina Visao geral mantem deliberadamente o fluxo legado como rota de
compatibilidade e comparacao.

## Comparacao com o baseline estrutural

Na 24UX-0, `app.py` possuia aproximadamente 2912 linhas.

Na medicao da 24UX-2, passou a possuir 3480 linhas.

A diferenca e de aproximadamente:

- 568 linhas;
- 19,5% de aumento.

Portanto, a reorganizacao melhorou a arquitetura da informacao, mas ainda
nao resolveu a concentracao fisica de codigo em `app.py`.

Isso permanece como divida arquitetural relevante.

## Medicao automatizada de superficie

Foi executada uma medicao via Streamlit AppTest em dois estados:

- projeto sem resultados;
- projeto com resultados.

Foram observados:

- elementos interativos;
- elementos de conteudo;
- metricas;
- tabelas;
- expanders;
- marcadores relacionados a auditoria;
- excecoes de execucao.

Essa medicao representa densidade estrutural.

Ela nao representa diretamente:

- rolagem em pixels;
- tempo humano;
- facilidade cognitiva;
- satisfacao do usuario.

## Superficie sem resultados

| Pagina | Interativos | Conteudo | Metricas | Tabelas | Expanders | Excecoes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Visao geral | 24 | 49 | 4 | 0 | 6 | 0 |
| Projeto | 18 | 33 | 4 | 0 | 5 | 0 |
| Ambientes e cargas | 21 | 13 | 0 | 0 | 2 | 0 |
| Circuitos e fases | 16 | 16 | 3 | 0 | 2 | 0 |
| Resultados | 17 | 21 | 3 | 0 | 2 | 0 |
| Revisao tecnica | 16 | 16 | 3 | 0 | 2 | 0 |
| Relatorios e exportacao | 16 | 23 | 3 | 0 | 3 | 0 |
| Avancado / Auditoria | 16 | 16 | 3 | 0 | 2 | 0 |

## Superficie com resultados

| Pagina | Interativos | Conteudo | Metricas | Tabelas | Expanders | Excecoes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Visao geral | 42 | 182 | 18 | 5 | 15 | 0 |
| Projeto | 19 | 32 | 4 | 0 | 5 | 0 |
| Ambientes e cargas | 32 | 20 | 1 | 1 | 2 | 0 |
| Circuitos e fases | 16 | 23 | 4 | 1 | 2 | 0 |
| Resultados | 17 | 40 | 6 | 2 | 3 | 0 |
| Revisao tecnica | 18 | 100 | 9 | 1 | 8 | 0 |
| Relatorios e exportacao | 21 | 30 | 3 | 0 | 4 | 0 |
| Avancado / Auditoria | 16 | 55 | 14 | 1 | 5 | 0 |

## Resultado automatizado principal

Com resultados gerados:

- Visao geral legada: 182 elementos de conteudo;
- pagina funcional mais densa: 100 elementos;
- reducao estrutural no pior caso multipagina: aproximadamente 45,1%.

Para elementos interativos:

- Visao geral legada: 42;
- pagina funcional com maior quantidade: 32;
- reducao: aproximadamente 23,8%.

Todas as paginas avaliadas apresentaram:

`0 excecoes`

durante a medicao.

Isso constitui evidencia de reducao material da concentracao da interface.

## Revisao tecnica

A pagina Revisao tecnica apresentou 100 elementos de conteudo com resultados
gerados.

Esse valor e significativamente menor que os 182 elementos da Visao geral
legada, mas ainda e superior ao das demais paginas funcionais.

A densidade da Revisao tecnica permanece como ponto de atencao para as
proximas etapas.

## Separacao de auditoria

A Fase 24UX-1b separou deliberadamente Revisao tecnica de Avancado /
Auditoria.

Os testes de regressao continuam responsaveis por proteger essa separacao.

Termos como `fingerprint` podem aparecer dentro de evidencias de revisao sem
significar que o bloco operacional de auditoria foi duplicado.

A informacao avancada permanece concentrada na area de Auditoria.

## Validacao humana interna

Foi realizada uma comparacao manual do Fluxo A.

### Fluxo legado

Resultado observado:

- tempo aproximado: 40 segundos;
- alguma familiaridade previa com o aplicativo;
- dificuldade relatada mesmo com essa familiaridade;
- ao gerar os resultados, o retorno visual para o inicio da pagina causou
  confusao;
- localizar a potencia prevista exigiu maior esforco.

### Fluxo multipagina

Resultado observado:

- tempo aproximado: 20 segundos;
- o fluxo foi considerado relativamente facil;
- a separacao entre Projeto e Resultados tornou a tarefa mais direta;
- houve menos confusao para localizar o resultado.

### Comparacao

No teste individual:

`40 s -> 20 s`

A reducao observada foi de aproximadamente:

`50%`

Esse valor deve ser tratado somente como evidencia interna preliminar.

Nao e uma medicao estatisticamente generalizavel porque:

- existe apenas um participante;
- o participante ja conhecia parcialmente o projeto.

## Validacao em dispositivo movel

A beta publica foi aberta em dispositivo movel.

Foi confirmado que:

- a aplicacao abre normalmente;
- as oito areas permanecem acessiveis;
- em tela pequena a navegacao utiliza menu lateral;
- a interface multipagina continua funcional.

Ainda nao foi medido se usuarios externos descobrem facilmente esse menu.

## Validacao externa

Foi planejada validacao com pessoas sem experiencia anterior no
EletroCopilot.

Os criterios previstos incluem:

- tempo de tarefa;
- conclusao sem ajuda;
- hesitacoes;
- facilidade para localizar funcoes;
- clareza do proximo passo;
- comportamento em desktop e celular.

Nao foi possivel obter participantes externos durante esta subfase.

Portanto:

**A VALIDACAO EXTERNA NAO FOI EXECUTADA E PERMANECE PENDENTE.**

A ausencia dessa rodada nao pode ser usada como evidencia de que a
usabilidade para novos usuarios esta comprovada.

## Tratamento da pendencia

A beta publica permanece disponivel para validacao posterior.

Caso sejam obtidos testadores externos, os resultados devem preferencialmente
ser incorporados antes da decisao arquitetural final da Fase 24UX-4.

Assim, feedback externo ainda podera influenciar a escolha final.

A ausencia temporaria desses participantes nao bloqueia o spike comparativo
da Fase 24UX-3.

## Evidencias favoraveis

As evidencias atuais mostram que:

- a arquitetura multipagina reduziu a concentracao visual;
- nenhuma excecao apareceu na medicao automatizada;
- responsabilidades foram separadas por pagina;
- Projeto e Resultados possuem fluxos distintos;
- Revisao e Auditoria possuem responsabilidades distintas;
- Relatorios preserva o bloqueio de resultados desatualizados;
- o teste interno do Fluxo A foi mais rapido no multipagina;
- a interface reorganizada funciona em dispositivo movel;
- AppTest protege as paginas e jornadas principais.

## Limitacoes atuais

Continuam registradas:

- `app.py` permanece grande;
- `app.py` cresceu em relacao ao baseline;
- Revisao tecnica continua relativamente densa;
- Visao geral ainda contem o fluxo legado;
- nao houve validacao externa;
- experiencia movel ainda nao foi avaliada por usuarios externos;
- contagem estrutural nao equivale a rolagem real;
- existe apenas uma comparacao humana interna.

## Gate da 24UX-2

O gate e classificado como:

**FAVORAVEL PARA PROSSEGUIR A COMPARACAO ARQUITETURAL, COM RESSALVAS.**

Isso significa que:

- existe evidencia de melhoria material da organizacao Streamlit;
- Streamlit ainda nao foi escolhido como frontend definitivo;
- a UX ainda nao foi validada externamente;
- a divida arquitetural de `app.py` continua relevante;
- uma comparacao controlada com outra alternativa continua justificavel.

## Decisao

A decisao da 24UX-2 e:

**manter o Streamlit reorganizado como baseline funcional e prosseguir para
um spike NiceGUI pequeno e controlado na 24UX-3.**

Essa decisao nao autoriza:

- migracao ampla;
- remocao do Streamlit;
- duplicacao integral da aplicacao;
- alteracao do motor tecnico;
- novas regras eletricas;
- novas regras normativas;
- sugestao automatica de fase.

## Criterios para a 24UX-3

O spike deve ser comparado observando:

- quantidade e clareza das acoes;
- concentracao visual;
- navegacao;
- gerenciamento de estado;
- testabilidade;
- acoplamento ao framework;
- responsividade;
- complexidade operacional;
- custo de migracao;
- reaproveitamento do motor existente;
- reaproveitamento dos presenters existentes.

NiceGUI nao e considerado escolhido antecipadamente.

## Invariantes preservados

A Fase 24UX-2 nao altera:

- domain;
- application;
- engineering;
- ruleset;
- Calculation Ledger;
- JSON;
- fingerprints;
- digests;
- freshness;
- calculos de corrente;
- balanceamento;
- persistencia;
- relatorios de producao.

Continuam validos:

- IA nao executa calculo de engenharia;
- presentation nao implementa regra eletrica;
- JSON persiste entradas e nao resultados derivados;
- planos parciais permanecem explicitos;
- resultados stale permanecem bloqueados;
- nao existe alegacao de conformidade completa com a NBR 5410;
- sugestao automatica permanece reservada para a Fase 24E.

## Estado de saida

Ao final da Fase 24UX-2:

- inventario estrutural: concluido;
- medicao automatizada: concluida;
- comparacao interna do Fluxo A: concluida;
- smoke em dispositivo movel: concluido;
- validacao externa: pendente;
- decisao de migracao: nao tomada;
- Streamlit reorganizado: baseline mantido;
- gate para comparacao: favoravel com ressalvas.

## Proxima etapa

A proxima subfase e:

**24UX-3 - spike controlado NiceGUI.**

O spike deve ser:

- pequeno;
- reversivel;
- comparavel;
- sem portar a aplicacao inteira;
- sem alterar o motor de engenharia.

A escolha final do frontend permanece reservada para a Fase 24UX-4 por meio
de ADR.
