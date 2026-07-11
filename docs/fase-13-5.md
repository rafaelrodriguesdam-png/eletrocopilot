# Fase 13.5 - Governanca de Adicao de Colaboradores

## Objetivo

Definir criterios, checklist e politica de convite para futuros colaboradores
do GitHub privado do EletroCopilot.

Esta fase nao adiciona colaboradores, nao altera permissoes no GitHub e nao
executa push automatico.

## Documentacao criada

- `docs/governanca-colaboradores.md`;
- `docs/fase-13-5.md`.

## Perfis definidos

- Dono/mantenedor do projeto.
- Colaborador tecnico.
- Integrante do grupo com pouco conhecimento em programacao.
- Pessoa avaliadora/professor.
- Pessoa que so precisa ver demonstracao.

Para cada perfil, a governanca define se o acesso ao GitHub faz sentido, que
tipo de ajuda pode prestar, o que nao deve fazer e quando precisa de
orientacao.

## Checklist de convite

Antes de convidar alguem, revisar:

- repositorio privado;
- ausencia de PDF da ABNT NBR 5410;
- ausencia de normas privadas/licenciadas;
- ausencia de `.env`, senhas, tokens, chaves ou API keys;
- ausencia de `.venv/`, `work/`, `site/`, caches e logs;
- entendimento de que GitHub privado nao e site online;
- entendimento de que a interface roda localmente;
- regra de nao trabalhar direto na `main`;
- fluxo de branch;
- fluxo para relatar bug;
- fluxo para pedir revisao.

## Regras registradas

- Nunca trabalhar direto na `main`.
- Nao fazer push direto na `main`.
- Criar branch por tarefa.
- Fazer commits pequenos.
- Rodar testes antes de pedir revisao.
- Nao alterar motor, calculos ou normas sem fase aprovada.
- Nao implementar funcionalidade fora do escopo.
- Nao subir arquivos pessoais.
- Nao subir normas, PDFs, `.env`, senhas, tokens ou chaves.

## Politica de revisao

- Toda mudanca deve ser revisada antes de ir para `main`.
- Mudancas em calculo ou norma exigem revisao rigorosa.
- Mudancas de documentacao podem ter revisao mais simples.
- Bugs devem ser reproduziveis antes da correcao sempre que possivel.
- Pull Requests podem ser adotados futuramente.
- Nao aceitar "vibe code" sem teste, explicacao e revisao.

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
- publicacao de release;
- push automatico.

## Proxima recomendacao

A proxima fase pode ser um checklist operacional para convite real de
colaboradores ou uma etapa de organizacao de issues e templates, ainda sem
deploy e sem novas funcionalidades tecnicas.

