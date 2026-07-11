# Fase 13.8 - Triagem e Priorizacao de Backlog/Issues Futuras

## Objetivo

Criar uma documentacao de triagem e priorizacao para organizar o backlog futuro
do EletroCopilot antes de novas implementacoes.

Esta fase evita mudancas improvisadas e prepara o projeto para evoluir por
issues e fases pequenas.

## Arquivos criados

- `docs/backlog-priorizacao.md`;
- `docs/fase-13-8.md`.

## Responsabilidades da fase

Esta fase registra:

- o que e backlog;
- o que e issue;
- por que organizar antes de implementar;
- como evitar "vibe code";
- como transformar ideias em fases pequenas;
- categorias de backlog;
- niveis de prioridade;
- criterios de classificacao;
- regras de triagem;
- exemplos de issues futuras;
- sequencia recomendada de proximas fases.

## Categorias definidas

As categorias de backlog sao:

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

## Prioridades definidas

Foram definidos os seguintes niveis:

- P0: quebra o MVP ou impede apresentacao;
- P1: importante para apresentacao ou uso local;
- P2: melhoria util, mas nao urgente;
- P3: ideia futura ou melhoria avancada;
- Bloqueado: depende de norma oficial/licenciada, decisao tecnica ou fase
  anterior.

## Exemplos de issues futuras

Foram registrados exemplos para:

- editar/remover ambientes na interface;
- salvar/carregar projeto em JSON;
- gerar PDF do relatorio consolidado;
- melhorar tabela de resultados;
- criar pagina "sobre o projeto" na interface;
- preparar deploy futuro;
- estudar IA controlada;
- carregar dados oficiais/licenciados de condutores;
- estudar disjuntores;
- estudar queda de tensao.

Cada exemplo recebeu categoria, prioridade sugerida, motivo, dependencias,
riscos e indicacao se deve virar fase propria.

## Sequencia recomendada

A sequencia recomendada e:

1. Fase 14 - Edicao e remocao de ambientes e cargas na interface.
2. Fase 15 - Salvar e carregar projeto em JSON local.
3. Fase 16 - PDF do relatorio consolidado.
4. Fase 17 - IA controlada apenas para entrada assistida e explicacao.
5. Fase futura - Carga oficial/licenciada de dados de condutores.
6. Fase futura - Disjuntores.
7. Fase futura - Queda de tensao.

Essa ordem prioriza qualidade de uso local e persistencia simples antes de
saidas formais, IA e calculos normativos mais criticos.

## Escopo preservado

Esta fase nao implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticacao ou SaaS;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas;
- novas funcionalidades de interface.

Tambem nao executa:

- adicao de colaboradores;
- alteracao de permissoes no GitHub;
- configuracao de deploy;
- configuracao de GitHub Actions;
- publicacao de release;
- push automatico.

## Proxima recomendacao

A proxima fase recomendada e a Fase 14: edicao e remocao de ambientes e cargas
na interface, mantendo o motor deterministico e as regras normativas intactas.

