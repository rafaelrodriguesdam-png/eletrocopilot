# ADR 0010 - Manter Streamlit multipagina como frontend atual

Status: Aceita

Data: 2026-08-30

Relacionamento: atualiza o contexto de frontend da ADR 0001 sem invalidar a
fronteira arquitetural entre interface e motor.

## Contexto

A ADR 0001 adotou Streamlit como interface local do MVP em um momento em que
o EletroCopilot ainda nao possuia beta publica nem a organizacao multipagina
atual.

Desde entao, a interface e o produto evoluiram.

A Fase 24UX foi criada para evitar que uma eventual troca de frontend fosse
decidida apenas por preferencia visual ou por antecipacao.

A avaliacao incluiu:

- baseline estrutural e de experiencia na 24UX-0;
- decomposicao inicial de estado na 24UX-1a;
- reorganizacao Streamlit multipagina na 24UX-1b;
- validacao mensuravel do Streamlit reorganizado na 24UX-2;
- spike pequeno e reversivel com NiceGUI na 24UX-3.

Na 24UX-2, o Streamlit reorganizado apresentou melhora material em relacao a
interface legada.

No ensaio humano interno do Fluxo A, o tempo observado caiu de aproximadamente
40 segundos para 20 segundos.

A validacao externa de UX permanece pendente e esse resultado interno nao deve
ser interpretado como evidencia estatistica generalizavel.

A 24UX-3 demonstrou que NiceGUI e tecnicamente viavel e que o motor existente
pode ser reaproveitado sem duplicar regras eletricas.

Entretanto, o spike tambem evidenciou custos adicionais de dependencia,
operacao, testes, ciclo de vida do framework e acabamento visual.

O experimento NiceGUI foi removido ao final da 24UX-3 e nao deixou dependencia
ou codigo experimental no produto.

## Decisao

Manter o Streamlit multipagina como frontend oficial do EletroCopilot no
estado atual do projeto.

Nao realizar migracao ampla para NiceGUI ou para outro framework nesta etapa.

NiceGUI permanece registrado como alternativa tecnicamente viavel, nao como
tecnologia rejeitada.

A prioridade imediata permanece na evolucao funcional e tecnica do produto,
sem bloquear o roadmap por uma migracao de frontend que ainda nao possui
beneficio comprovado suficiente.

## Motivos

A decisao se apoia nos seguintes fatores:

- o Streamlit multipagina ja apresenta melhoria observavel de navegacao;
- a beta e os testes existentes ja utilizam Streamlit;
- o motor permanece suficientemente desacoplado para permitir futura troca;
- NiceGUI demonstrou viabilidade, mas exige maior investimento de interface;
- uma migracao agora aumentaria superficie de manutencao e testes;
- requisitos definitivos de interface ainda nao estao maduros;
- nao existe evidencia atual de que o frontend seja o principal bloqueio do
  desenvolvimento funcional.

## Consequencias positivas

- preserva a estabilidade da interface e da beta atuais;
- evita adicionar dependencias sem necessidade imediata;
- permite concentrar esforco no roadmap funcional;
- preserva testes e fluxo de deploy ja existentes;
- mantem aberta a possibilidade de futura troca de frontend;
- evita duplicacao ou migracao prematura de codigo de apresentacao.

## Consequencias negativas e dividas aceitas

- Streamlit possui menor liberdade visual que frontends mais customizaveis;
- app.py permanece com concentracao arquitetural relevante;
- alguns contratos reutilizaveis ainda carregam nomes associados a Streamlit;
- a pagina Visao geral ainda preserva temporariamente a interface legada como
  camada de compatibilidade e controle de regressao; sua remocao exige
  migracao planejada da suite AppTest;
- validacao externa da UX permanece pendente;
- necessidades futuras de interacao mais rica podem exigir nova avaliacao.

Essas dividas sao aceitas conscientemente e nao devem ser confundidas com uma
decisao de manter Streamlit indefinidamente.

## Gatilhos para reavaliacao

A escolha de frontend deve ser reaberta caso um ou mais dos seguintes cenarios
se tornem relevantes:

- requisitos funcionais e de UX se estabilizem o suficiente para avaliar o
  frontend sobre um produto mais completo;
- limitacoes recorrentes do Streamlit passem a bloquear fluxos importantes;
- sejam necessarias interacoes, layout ou gerenciamento de estado que exijam
  contornos excessivos no framework atual;
- requisitos de autenticacao, integracao, escala ou deploy mudem de forma
  material;
- validacao com usuarios demonstre problemas relevantes que nao possam ser
  resolvidos de forma razoavel no Streamlit;
- o custo de manutencao do frontend atual passe a superar de forma justificavel
  o custo de migracao.

Uma nova avaliacao deve novamente comparar alternativas com tarefas e criterios
equivalentes, evitando escolha baseada somente em aparencia.

## Relacao com a ADR 0001

A ADR 0001 permanece como registro historico da escolha inicial de Streamlit
para o MVP local.

A presente ADR atualiza essa decisao para o estado pos-24UX, no qual existe
interface multipagina e beta publica.

Permanece integralmente valida a regra arquitetural central da ADR 0001:

**a interface coleta entradas, chama fronteiras existentes e apresenta
resultados; regras e calculos eletricos nao pertencem ao frontend.**

## Limites

Esta ADR nao autoriza:

- mover calculos para presentation;
- adicionar regras eletricas ao Streamlit;
- persistir resultados derivados no JSON;
- esconder estados stale;
- criar recomendacao automatica de fase;
- afirmar conformidade completa com a NBR 5410;
- impedir uma futura migracao de frontend.

## Resultado

Streamlit multipagina permanece como frontend atual.

NiceGUI permanece como alternativa futura tecnicamente viavel.

A discussao de frontend deixa de bloquear a evolucao funcional do projeto e
somente deve ser reaberta mediante novos requisitos ou evidencias.
