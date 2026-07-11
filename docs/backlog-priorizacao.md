# Backlog e Priorizacao de Issues Futuras

## Objetivo

Este guia define como registrar, classificar e priorizar ideias, bugs e
melhorias futuras do EletroCopilot antes de qualquer implementacao.

O objetivo e evitar mudancas improvisadas, grandes demais ou fora de ordem.
Toda evolucao deve nascer de uma ideia clara, virar issue quando fizer sentido,
ser priorizada e depois ser quebrada em fase pequena.

## O que e backlog

Backlog e a lista organizada de trabalhos possiveis para o projeto.

Ele pode conter:

- bugs;
- melhorias de interface;
- ajustes de documentacao;
- tarefas de QA;
- ideias futuras;
- estudos tecnicos;
- fases bloqueadas por dependencia normativa ou arquitetural.

Backlog nao e compromisso automatico de implementacao. Ele ajuda o projeto a
decidir o que vem antes, o que vem depois e o que ainda nao deve ser feito.

## O que e issue

Issue e um item registrado no GitHub para discutir ou acompanhar um problema,
ideia ou tarefa.

Uma boa issue deve ter:

- titulo claro;
- descricao objetiva;
- categoria;
- prioridade sugerida;
- motivo;
- impacto esperado;
- riscos;
- dependencias;
- escopo fora da issue, quando houver.

## Por que organizar antes de implementar

Organizar antes evita:

- misturar bug, melhoria e nova funcionalidade;
- implementar algo sem necessidade real;
- alterar calculo sem fase propria;
- esconder risco normativo;
- criar mudancas grandes demais para revisar;
- quebrar a interface local antes de apresentacao;
- transformar GitHub privado em deploy ou ambiente de producao.

## Como evitar "vibe code"

No EletroCopilot, nenhuma mudanca deve entrar apenas porque "parece funcionar".

Antes de implementar, responder:

- qual problema esta sendo resolvido?
- quem se beneficia?
- qual area sera alterada?
- existe risco de calculo, norma ou seguranca?
- a mudanca cabe em uma fase pequena?
- quais testes serao necessarios?
- qual documentacao precisa mudar?
- existe dependencia anterior?

Se essas perguntas nao tiverem resposta, a ideia deve continuar no backlog.

## Como transformar ideias em fases pequenas

Uma ideia grande deve ser quebrada.

Exemplo ruim:

```text
Implementar PDF, banco, login, IA e deploy.
```

Exemplo melhor:

```text
Fase 14: editar e remover ambientes na interface.
Fase 15: salvar e carregar projeto em JSON local.
Fase 16: gerar PDF do relatorio consolidado.
Fase 17: estudar IA controlada para entrada e explicacao.
```

Cada fase deve ter objetivo, limites, testes, documentacao e criterios de
conclusao.

## Categorias de backlog

Usar estas categorias para organizar issues futuras:

- bugs;
- melhorias de interface;
- documentacao;
- QA/testes;
- relatorios e PDF futuro;
- salvar/carregar projeto em JSON;
- IA futura controlada;
- GitHub/colaboracao;
- deploy futuro;
- seguranca;
- calculo eletrico avancado;
- condutores oficiais/licenciados;
- disjuntores;
- queda de tensao;
- DR/DPS;
- eletrodutos;
- planta eletrica/diagrama unifilar;
- ideias de longo prazo.

## Niveis de prioridade

| Prioridade | Significado |
| --- | --- |
| P0 | Quebra o MVP ou impede apresentacao. |
| P1 | Importante para apresentacao ou uso local. |
| P2 | Melhoria util, mas nao urgente. |
| P3 | Ideia futura ou melhoria avancada. |
| Bloqueado | Depende de norma oficial/licenciada, decisao tecnica ou fase anterior. |

Prioridade nao mede apenas vontade. Ela deve considerar risco, dependencia,
impacto e maturidade do projeto.

## Criterios de classificacao

Classificar cada issue considerando:

- impacto no usuario;
- risco tecnico;
- risco normativo;
- risco de seguranca;
- esforco estimado;
- dependencias;
- necessidade de validacao profissional;
- se altera motor, calculo ou norma;
- se e apenas documentacao ou UX;
- se afeta apresentacao local;
- se precisa de fase propria.

## Regras de triagem

Toda issue deve seguir estas regras:

- ter descricao clara;
- bug deve ter passos para reproduzir;
- melhoria deve explicar o problema que resolve;
- mudanca em calculo ou norma exige fase propria;
- mudanca grande deve ser quebrada em fases menores;
- nada deve ser implementado sem escopo claro;
- nada sensivel deve ser anexado;
- PDF da ABNT NBR 5410 nao deve ser anexado;
- normas privadas/licenciadas nao devem ser versionadas;
- `.env`, senha, token, chave e arquivo pessoal nao devem entrar no GitHub;
- GitHub privado continua sendo repositorio de codigo, nao site online.

## Exemplos de issues futuras

| Exemplo | Categoria | Prioridade sugerida | Motivo | Dependencias | Riscos | Fase propria? |
| --- | --- | --- | --- | --- | --- | --- |
| Editar/remover ambientes na interface | Melhorias de interface | P1 | Facilita corrigir dados durante apresentacao e uso local. | Interface atual e fluxo de session state. | Baixo, desde que nao altere calculos. | Sim, Fase 14. |
| Salvar/carregar projeto em JSON | Salvar/carregar projeto em JSON | P1 | Permite reaproveitar exemplos sem banco de dados. | Modelo estavel de entrada/saida. | Medio: precisa validar dados carregados. | Sim, Fase 15. |
| Gerar PDF do relatorio consolidado | Relatorios e PDF futuro | P2 | Entrega uma saida mais apresentavel. | Relatorio consolidado e snapshots Markdown. | Medio: nao pode inventar resultado nem esconder limitacoes. | Sim, Fase 16. |
| Melhorar tabela de resultados | Melhorias de interface | P2 | Aumenta legibilidade dos resultados. | Interface atual. | Baixo, se usar dados ja calculados. | Pode ser fase curta. |
| Criar pagina "sobre o projeto" na interface | Melhorias de interface | P2 | Ajuda apresentacao e pessoas leigas. | Textos ja documentados. | Baixo, desde que nao prometa funcionalidades futuras como prontas. | Pode ser fase curta. |
| Preparar deploy futuro | Deploy futuro | P3 | Permite avaliar demonstracao remota. | Seguranca, configuracao, estrategia de hospedagem. | Alto: pode expor app, dados ou chaves. | Sim, fase propria. |
| Estudar IA controlada para entrada/explicacao | IA futura controlada | P3 | Pode melhorar experiencia sem calcular engenharia. | Contratos de DTO, seguranca e prompt injection. | Alto: IA nao pode decidir calculos. | Sim, fase propria. |
| Carregar dados oficiais/licenciados de condutores | Condutores oficiais/licenciados | Bloqueado | Necessario para uso profissional futuro de condutores. | Fonte oficial/licenciada e parametrizacao auditavel. | Alto: risco normativo e de direitos autorais. | Sim, fase propria. |
| Estudar disjuntores | Disjuntores | Bloqueado | Etapa futura de protecao dos circuitos. | Correntes, condutores, criterios normativos e referencias. | Alto: envolve seguranca e norma. | Sim, fase propria. |
| Estudar queda de tensao | Queda de tensao | Bloqueado | Etapa futura para verificacao de desempenho da instalacao. | Comprimentos, circuitos, condutores e criterios normativos. | Alto: depende de dados ainda nao modelados completamente. | Sim, fase propria. |

## Sequencia recomendada de proximas fases

Sequencia sugerida, sem implementacao nesta fase:

1. Fase 14 - Edicao e remocao de ambientes e cargas na interface.
2. Fase 15 - Salvar e carregar projeto em JSON local.
3. Fase 16 - PDF do relatorio consolidado.
4. Fase 17 - IA controlada apenas para entrada assistida e explicacao.
5. Fase futura - Carga oficial/licenciada de dados de condutores.
6. Fase futura - Disjuntores.
7. Fase futura - Queda de tensao.

Justificativa: primeiro melhorar ergonomia local e persistencia simples, depois
criar saida PDF a partir de relatorio ja congelado, e so entao estudar IA. As
etapas normativas mais criticas ficam bloqueadas ate haver dados oficiais,
criterios completos e revisao tecnica especifica.

## Quando uma ideia deve esperar

Uma ideia deve esperar quando:

- depende de dado oficial/licenciado ainda nao parametrizado;
- envolve calculo eletrico sem fase aprovada;
- exige seguranca que ainda nao foi modelada;
- mistura muitas mudancas em uma unica entrega;
- nao tem teste possivel definido;
- nao ha clareza sobre beneficio;
- pode sugerir conformidade completa com a NBR 5410 sem base.

## Fora do escopo deste guia

Este guia nao:

- adiciona colaboradores;
- altera permissoes no GitHub;
- configura deploy;
- configura GitHub Actions;
- publica release;
- faz push automatico;
- implementa PDF, IA, banco, login, disjuntores, queda de tensao, DR, DPS,
  eletrodutos ou cabos finais.

