# Pos-Push para GitHub Privado

> **Documento histórico:** este guia registra a preparação e a publicação
> inicial quando o repositório ainda era privado. O estado atual é descrito em
> `baseline-mvp-pos-fase-23j.md`.


## Estado atual

O primeiro push do EletroCopilot para um repositorio privado no GitHub foi
concluido manualmente.

Repositorio remoto configurado:

```text
https://github.com/rafaelrodriguesdam-png/eletrocopilot.git
```

A branch `main` local esta sincronizada com `origin/main`.

## O que isso significa

O GitHub privado agora funciona como:

- backup remoto do codigo;
- historico compartilhavel do desenvolvimento;
- base para colaboracao futura;
- ponto de referencia para o marco `MVP Local Academico v0.1`.

Isso nao significa que o sistema esta online.

## GitHub privado nao e deploy

GitHub privado guarda codigo e documentacao. Ele nao executa automaticamente a
interface Streamlit para usuarios finais.

A interface ainda roda localmente:

```powershell
uv run streamlit run streamlit_app.py
```

E o acesso continua sendo local:

```text
http://127.0.0.1:8501
```

Esse endereco funciona apenas no computador que esta executando o Streamlit.

## Colaboradores

Colaboradores ainda nao foram adicionados.

Antes de adicionar alguem:

- confirmar que a pessoa precisa acessar o codigo;
- explicar que o repositorio e privado;
- explicar que normas privadas/licenciadas nao devem ser enviadas ao GitHub;
- explicar que `.env`, senhas, tokens e chaves nunca devem ser commitados;
- combinar fluxo de branch, commit e revisao.

## Como conferir se o repositorio esta privado

No GitHub, conferir manualmente:

- a pagina do repositorio mostra indicador de repositorio privado;
- em `Settings`, a visibilidade deve estar como privada;
- a lista de colaboradores deve conter apenas pessoas autorizadas;
- a aba `Actions` nao deve conter deploy configurado sem aprovacao;
- a aba `Pages`, se existir, nao deve estar publicando o projeto sem aprovacao.

Esta fase nao altera configuracoes do GitHub.

## Como conferir se arquivos sensiveis nao foram enviados

Localmente, antes de qualquer novo push:

```powershell
git status
git ls-files
git check-ignore -v .agents/ .venv/ work/ site/ normas_privadas/ normas_licenciadas/ private_norms/ .env
```

Procurar especialmente:

- PDFs da ABNT NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- tokens;
- senhas;
- chaves;
- `.venv/`;
- `work/`;
- `site/`;
- `.agents/`;
- bancos locais;
- logs e caches.

## Fluxo futuro de trabalho

Fluxo recomendado para proximas fases:

1. Criar branch da fase:

   ```powershell
   git switch -c fase-x-nome-curto
   ```

2. Implementar a fase com escopo pequeno.
3. Rodar validacoes:

   ```powershell
   uv run black .
   uv run ruff check .
   uv run mypy src tests
   uv run pytest
   uv run mkdocs build --strict
   git diff --check
   ```

4. Revisar `git status`.
5. Fazer commit claro.
6. Fazer push da branch somente quando aprovado.
7. Abrir Pull Request no futuro, se o fluxo de colaboracao pedir revisao.

## Sugestao para o campo About do GitHub

Sugestao curta:

```text
Copiloto academico para projetos eletricos residenciais com motor deterministico em Python.
```

Nao configurar automaticamente nesta fase.

## Fora do escopo

Esta fase nao adiciona colaboradores, nao configura deploy, nao publica release
e nao altera configuracoes remotas.

Tambem nao implementa PDF, IA, banco, login, disjuntores, queda de tensao, DR,
DPS, eletrodutos, diagrama unifilar, planta eletrica ou selecao final de cabos.
