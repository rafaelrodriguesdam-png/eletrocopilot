# Fase 13.4 - Guia de Colaboracao Privada

## Objetivo

Criar um guia de colaboracao privada para orientar futuros integrantes do grupo
sobre como acessar, rodar, contribuir e trabalhar no EletroCopilot com
seguranca.

Esta fase nao adiciona colaboradores, nao configura deploy e nao altera o motor
de engenharia.

## Documentacao criada

- `docs/colaboracao-privada.md`;
- `docs/fase-13-4.md`.

## Decisoes registradas

- GitHub privado e repositorio de codigo, nao site online.
- Pessoas que querem apenas ver a demonstracao nao precisam acessar o GitHub.
- Colaboradores tecnicos devem trabalhar em branches, nunca direto na `main`.
- Pull Requests podem ser adotados futuramente para revisao.
- Validacoes devem rodar antes de pedir revisao.
- Arquivos sensiveis, normas privadas/licenciadas e artefatos locais nao devem
  ser versionados.
- Motor, calculos e regras normativas so devem ser alterados em fase propria e
  aprovada.

## Fluxo recomendado

1. Criar branch para a tarefa.
2. Implementar escopo pequeno.
3. Rodar ferramentas de qualidade e testes.
4. Revisar `git status` e `git diff`.
5. Fazer commit claro.
6. Pedir revisao antes de mergear.
7. Usar Pull Request quando o grupo adotar revisao pelo GitHub.

## Regras de seguranca reforcadas

Nao versionar:

- PDF da ABNT NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- senha, token, chave ou API key;
- `.venv/`;
- `work/`;
- `site/`;
- caches;
- logs;
- arquivos pessoais.

Nao implementar sem fase propria:

- PDF;
- IA;
- banco de dados;
- login;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas.

## Escopo preservado

Esta fase nao executa:

- adicao de colaboradores;
- configuracao de deploy;
- publicacao de release;
- mudanca de permissoes no GitHub;
- push automatico.

Tambem nao altera:

- motor de engenharia;
- regras normativas;
- calculos;
- interface;
- dados oficiais/licenciados da NBR 5410.

## Proxima recomendacao

Depois desta fase, a proxima etapa pode ser uma revisao de governanca para
adicionar colaboradores ao repositorio privado, ainda sem deploy, ou uma fase
tecnica futura aprovada separadamente.

