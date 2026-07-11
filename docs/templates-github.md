# Templates GitHub

## Objetivo

Os templates GitHub padronizam relatos de bug, sugestoes de melhoria, pedidos
de documentacao e Pull Requests.

Eles ajudam o grupo a revisar mudancas com mais seguranca, evitando relatos
incompletos, branches grandes demais e envio acidental de arquivos sensiveis.

## Templates criados

- `.github/ISSUE_TEMPLATE/bug_report.md`;
- `.github/ISSUE_TEMPLATE/feature_request.md`;
- `.github/ISSUE_TEMPLATE/documentation.md`;
- `.github/ISSUE_TEMPLATE/config.yml`;
- `.github/pull_request_template.md`.

## Bug report

Usar quando algo nao funciona como esperado.

O template pede:

- descricao do problema;
- area afetada;
- passos para reproduzir;
- comportamento esperado;
- comportamento observado;
- dados usados;
- prints ou mensagens;
- branch e ambiente;
- confirmacao de que nada sensivel foi anexado.

Bugs devem ser reproduziveis sempre que possivel.

## Feature request

Usar para sugerir uma melhoria ou ideia futura.

O template pede:

- problema que a melhoria resolve;
- proposta resumida;
- impacto esperado;
- area afetada;
- se envolve calculo, norma ou seguranca;
- se precisa de fase propria.

Ideias que envolvem calculo eletrico, regra normativa ou seguranca devem ser
tratadas com mais rigor e aprovacao antes de implementacao.

## Documentation

Usar para sugerir correcao ou melhoria de documentacao.

O template pede:

- pagina afetada;
- trecho confuso;
- sugestao de melhoria;
- publico-alvo;
- tipo de mudanca;
- confirmacao de que a sugestao nao remove avisos de escopo.

## Pull Request

O template de Pull Request exige:

- descricao clara da mudanca;
- tipo de mudanca;
- escopo;
- testes executados;
- checklist de seguranca;
- justificativa se houver alteracao em motor, calculo, norma ou seguranca;
- pontos para revisao.

O objetivo e impedir merges sem contexto, sem teste ou com arquivos indevidos.

## Reforcos de seguranca

Os templates lembram que nao se deve anexar ou versionar:

- PDF da ABNT NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- senha;
- token;
- chave;
- arquivo pessoal;
- `.venv/`;
- `work/`;
- `site/`;
- caches;
- logs.

Tambem reforcam que GitHub privado nao e site online e que a interface roda
localmente.

## Fora do escopo

Templates nao adicionam colaboradores, nao configuram deploy, nao publicam
release e nao alteram permissoes do GitHub.

Tambem nao implementam PDF, IA, banco, login, disjuntores, queda de tensao, DR,
DPS, eletrodutos ou cabos finais.

