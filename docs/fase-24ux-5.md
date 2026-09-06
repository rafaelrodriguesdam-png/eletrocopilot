# Fase 24UX-5 - Consolidacao do frontend escolhido

## Objetivo

Encerrar a Fase 24UX consolidando a alternativa de frontend escolhida
na ADR 0010, sem iniciar uma nova migracao ampla antes da Fase 24E.

## Contexto

As Fases 24UX-0 a 24UX-4 estabeleceram:

- baseline de UX e arquitetura;
- decomposicao inicial de estado;
- interface Streamlit multipagina com oito areas funcionais;
- validacao mensuravel da reorganizacao;
- spike controlado com NiceGUI;
- ADR 0010 mantendo Streamlit multipagina como frontend atual.

A 24UX-5 foi reservada para consolidar essa escolha e verificar se
restavam residuos que justificassem uma alteracao pequena e segura.

## Investigacao da Visao geral

Durante a consolidacao foi identificado que a pagina `Visao geral`
ainda executa `render_legacy_application()`.

Tambem foi identificado `render_multipage_placeholder()` sem referencias
ativas.

Foi realizada uma tentativa controlada de substituir a Visao geral
legada por uma pagina compacta e remover os residuos da migracao.

A alteracao local mostrou que a remocao e tecnicamente possivel.

Entretanto, a verificacao da suite revelou acoplamento relevante dos
AppTests ao contrato historico da interface de pagina unica.

O inventario encontrou:

- 42 arquivos de teste em `tests/unit/presentation`;
- 19 arquivos contendo uso de `start_app()`;
- 8 arquivos contendo uso de `AppTest.from_file`;
- 17 arquivos importando o helper central de AppTest;
- 2 arquivos com implementacoes locais de `_start_app()`.

As falhas observadas demonstraram que muitas jornadas de teste ainda
esperam encontrar simultaneamente, na pagina inicial, controles que
agora pertencem a paginas funcionais diferentes.

Entre os contratos historicos identificados estavam:

- cadastro de ambientes;
- carregamento do exemplo residencial;
- geracao de resultados;
- importacao e exportacao JSON;
- circuitos e ligacoes;
- revisao;
- auditoria;
- relatorios e CSV.

## Decisao

Nao ampliar a 24UX-5 para uma migracao extensa da suite AppTest.

A tentativa funcional de remocao da interface legada foi integralmente
restaurada antes do fechamento da fase.

Assim:

- Streamlit multipagina permanece como frontend atual;
- as oito areas funcionais continuam disponiveis;
- a Visao geral legada permanece temporariamente como compatibilidade;
- sua remocao futura deve ocorrer junto de uma migracao planejada dos
  AppTests para jornadas explicitamente multipagina;
- NiceGUI continua sendo alternativa futura, conforme ADR 0010;
- nenhuma nova dependencia de frontend e introduzida.

A permanencia temporaria da Visao geral legada e uma divida tecnica
explicita, e nao uma decisao de manter a interface de pagina unica
indefinidamente.

## Correcao documental

A ADR 0010 possuia um caractere de controle antes da referencia a
`pp.py` na lista de dividas arquiteturais.

O arquivo correto e `app.py`.

A referencia foi corrigida nesta fase sem alterar a decisao arquitetural
da ADR.

## Escopo final

A 24UX-5 e encerrada de forma documental.

Nao permanecem alteracoes desta fase em:

- codigo de producao;
- motor de engenharia;
- calculos;
- regras normativas;
- persistencia JSON;
- contratos de resultados;
- dependencias;
- deploy;
- testes de producao.

## Invariantes preservados

Continuam validas as seguintes restricoes:

- regras e calculos eletricos nao pertencem ao frontend;
- JSON persiste entradas, nao resultados derivados;
- resultados stale permanecem explicitos;
- resultados derivados stale nao devem ser apresentados como atuais;
- nenhuma sugestao automatica de fase e introduzida;
- condutores continuam limitados pelas fontes oficiais/licenciadas
  disponiveis;
- o projeto nao afirma conformidade completa com a NBR 5410;
- a Fase 24E nao foi antecipada.

## Dividas mantidas

Permanecem registradas:

- concentracao arquitetural relevante em `app.py`;
- contratos reutilizaveis ainda nomeados em torno de Streamlit;
- validacao externa de UX pendente;
- Visao geral legada temporaria;
- migracao futura dos AppTests para jornadas explicitamente multipagina.

Essas dividas nao bloqueiam a retomada da evolucao funcional.

## Resultado

A Fase 24UX e considerada concluida.

O frontend atual permanece Streamlit multipagina, conforme ADR 0010.

A investigacao da 24UX-5 evitou transformar uma consolidacao pequena
em uma migracao ampla de testes sem beneficio funcional imediato.

## Proxima etapa

Com a 24UX encerrada, a proxima fase funcional planejada permanece
a Fase 24E, dedicada a sugestao deterministica de balanceamento.

Antes de iniciar a 24E, sera criado um dossie de continuidade do
EletroCopilot como checkpoint do estado pos-24UX.
