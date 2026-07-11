# Protecao da Main e Fluxo de Pull Request

## Objetivo

Este guia define como proteger a branch `main` do EletroCopilot e como usar
Pull Requests para revisar mudancas antes que elas entrem na versao estavel do
projeto.

Esta documentacao nao configura nenhuma regra automaticamente no GitHub. Ela
apenas descreve o processo recomendado para uso futuro.

## O que e a branch main

A branch `main` deve representar o estado estavel do projeto.

No EletroCopilot, isso significa:

- codigo validado;
- documentacao coerente;
- testes passando;
- escopo da fase respeitado;
- ausencia de arquivos sensiveis;
- ausencia de funcionalidades proibidas sem aprovacao previa.

A `main` nao deve ser usada para experimentos, tentativas rapidas ou mudancas
incompletas.

## Por que nao trabalhar direto na main

Trabalhar direto na `main` aumenta o risco de:

- quebrar a interface local;
- alterar calculos sem revisao;
- remover avisos de limitacao;
- versionar arquivos sensiveis;
- misturar assuntos diferentes no mesmo commit;
- perder uma versao estavel antes da apresentacao ou revisao.

Toda mudanca deve nascer em uma branch de fase ou tarefa. A `main` recebe a
mudanca apenas depois de revisao.

## O que e Pull Request

Pull Request, ou PR, e uma solicitacao de revisao.

Ele mostra:

- quais arquivos mudaram;
- quais linhas foram adicionadas ou removidas;
- qual objetivo da mudanca;
- quais testes foram executados;
- quais riscos existem;
- se a documentacao foi atualizada.

O PR e o local certo para revisar antes de mergear na `main`.

## Quando abrir Pull Request

Abrir PR quando a branch tiver uma mudanca revisavel, por exemplo:

- uma fase concluida;
- uma correcao de bug;
- uma melhoria de documentacao;
- um ajuste pequeno de interface;
- novos testes;
- um refino de governanca do repositorio.

Nao abrir PR com trabalho incompleto como se estivesse pronto para merge. Se
for necessario compartilhar progresso, deixar isso claro no titulo ou na
descricao.

## Fluxo recomendado

1. Atualizar a `main` local:

   ```powershell
   git switch main
   git pull
   ```

2. Criar uma branch de fase ou tarefa:

   ```powershell
   git switch -c fase-x-nome-curto
   ```

3. Implementar uma mudanca pequena e focada.
4. Rodar validacoes:

   ```powershell
   uv run black .
   uv run ruff check .
   uv run mypy src tests
   uv run pytest
   uv run mkdocs build --strict
   git diff --check
   ```

5. Revisar o que mudou:

   ```powershell
   git status
   git diff
   ```

6. Fazer commit com mensagem clara.
7. Abrir Pull Request no GitHub.
8. Revisar o diff do PR.
9. Confirmar que nao ha arquivos sensiveis.
10. Confirmar que o escopo da fase foi respeitado.
11. Fazer merge apenas depois da revisao.
12. Apagar a branch remota se ela nao for mais necessaria.

## Como revisar uma mudanca

Uma boa revisao deve responder:

- a mudanca faz exatamente o que a fase pediu?
- existe alteracao fora do escopo?
- algum calculo foi alterado sem justificativa?
- algum aviso de responsabilidade foi removido?
- os testes cobrem o comportamento alterado?
- a documentacao foi atualizada quando necessario?
- algum arquivo sensivel entrou no diff?
- o projeto continua sem funcionalidades proibidas nesta fase?

Quando houver duvida tecnica, nao fazer merge. Registrar a pergunta no PR ou
voltar a discussao para a fase correspondente.

## Como aprovar uma mudanca

Aprovar uma mudanca quando:

- o objetivo esta claro;
- o diff e pequeno o suficiente para revisar;
- os testes e validacoes passaram;
- nao ha arquivos sensiveis;
- a documentacao esta coerente;
- o escopo aprovado foi respeitado;
- riscos e limitacoes foram declarados.

## Como rejeitar ou pedir ajuste

Pedir ajuste quando:

- o PR mistura assuntos diferentes;
- nao ha teste para mudanca relevante;
- a documentacao ficou incoerente;
- o diff inclui arquivo indevido;
- o texto afirma conformidade completa com a NBR 5410;
- a mudanca implementa funcionalidade proibida sem fase aprovada;
- a alteracao em calculo, norma ou seguranca nao tem justificativa tecnica.

Rejeitar nao significa descartar a ideia. Significa que ela ainda nao esta
pronta para entrar na `main`.

## Quando fazer merge

Fazer merge somente quando:

- o PR foi revisado;
- todos os comandos exigidos passaram;
- o checklist de seguranca foi conferido;
- o escopo esta correto;
- nao ha arquivos sensiveis;
- nao ha funcionalidades proibidas;
- a `main` esta atualizada, quando possivel.

## Quando nao fazer merge

Nao fazer merge quando:

- existem falhas de teste sem explicacao;
- o PR inclui PDF da NBR 5410;
- o PR inclui normas privadas/licenciadas;
- o PR inclui `.env`, senha, token, chave ou arquivo pessoal;
- o PR inclui `.venv/`, `work/`, `site/`, caches ou logs;
- o PR altera motor, calculo ou norma sem fase propria;
- o PR implementa PDF, IA, banco, login, deploy, disjuntores, queda de tensao,
  DR, DPS, eletrodutos ou cabos finais sem aprovacao explicita;
- o PR remove avisos de limitacao, responsabilidade ou validacao profissional.

## Checklist antes de merge

Conferir antes de qualquer merge:

- `git status` esta limpo na branch revisada;
- `uv run black .` passou;
- `uv run ruff check .` passou;
- `uv run mypy src tests` passou;
- `uv run pytest` passou;
- `uv run mkdocs build --strict` passou;
- `git diff --check` passou;
- nao ha PDF da NBR 5410;
- nao ha normas privadas/licenciadas;
- nao ha `.env`, senha, token, chave ou arquivo pessoal;
- nao ha `.venv/`, `work/`, `site/`, caches ou logs;
- documentacao foi atualizada quando necessario;
- escopo da fase foi respeitado;
- avisos de responsabilidade continuam presentes;
- GitHub privado nao foi tratado como deploy online.

## Classificacao de mudancas

| Tipo de mudanca | Revisao recomendada |
| --- | --- |
| Documentacao simples | Revisao leve de clareza, escopo e consistencia. |
| Interface | Revisao visual, teste manual e testes automatizados quando houver funcoes auxiliares. |
| Testes | Confirmar que os testes realmente protegem comportamento e nao reduzem cobertura sem motivo. |
| Motor de engenharia | Revisao rigorosa, justificativa tecnica, testes comuns, extremos e invalidos. |
| Regras normativas | Revisao rigorosa, referencias internas, hipoteses, limitacoes e rastreabilidade. |
| Seguranca | Revisao rigorosa, foco em dados sensiveis, validacao e riscos futuros. |
| GitHub/infraestrutura | Confirmar que nao ha deploy, segredo, permissao indevida ou automacao nao aprovada. |

Mudancas em calculo eletrico, norma, condutores, disjuntores, queda de tensao,
seguranca ou dados oficiais/licenciados devem ter fase propria e revisao
cuidadosa.

## Protecao da main no GitHub

Quando o grupo decidir configurar protecao de branch, fazer manualmente no
GitHub.

Caminho usual:

1. Abrir o repositorio no GitHub.
2. Entrar em `Settings`.
3. Procurar `Branches` ou `Rulesets`.
4. Criar regra para proteger `main`.
5. Exigir Pull Request antes de merge.
6. Exigir branch atualizada antes de merge, se possivel.
7. Exigir revisao antes de merge quando houver colaboradores.
8. Bloquear push direto na `main`, se a configuracao estiver disponivel.

Esta fase nao executa essa configuracao automaticamente.

## Colaboradores leigos

Colaboradores com pouca experiencia tecnica podem ajudar sem alterar a `main`.

Eles podem:

- abrir issue com ajuda;
- testar a interface local;
- sugerir textos;
- enviar prints;
- apontar confusoes;
- revisar roteiro de apresentacao;
- pedir ajuda antes de alterar codigo.

Eles nao devem:

- trabalhar direto na `main`;
- fazer merge;
- alterar calculos;
- mexer em regras normativas;
- subir arquivos locais sem revisao.

## Mudancas criticas

Exigem fase propria, testes e revisao cuidadosa:

- alteracoes em calculo eletrico;
- alteracoes em norma;
- alteracoes em condutores;
- alteracoes em disjuntores;
- alteracoes em queda de tensao;
- alteracoes de seguranca;
- alteracoes em dados oficiais/licenciados;
- qualquer mudanca que possa sugerir conformidade profissional completa.

## Fora do escopo desta fase

Esta fase nao:

- adiciona colaboradores;
- altera permissoes no GitHub;
- configura branch protection automaticamente;
- configura GitHub Actions;
- configura deploy;
- publica release;
- faz push automatico;
- implementa PDF, IA, banco, login, disjuntores, queda de tensao, DR, DPS,
  eletrodutos ou cabos finais.

