# Pre-Push para GitHub Privado

> **Documento histórico:** este guia registra a preparação e a publicação
> inicial quando o repositório ainda era privado. O estado atual é descrito em
> `baseline-mvp-pos-fase-23j.md`.


## Objetivo

Este checklist deve ser usado antes do primeiro push do EletroCopilot para um
repositorio privado no GitHub.

Ele nao cria repositorio remoto, nao executa push e nao publica a interface.

## Checklist antes do primeiro push

1. Confirmar a branch atual:

   ```powershell
   git branch
   ```

2. Confirmar que o working tree esta limpo:

   ```powershell
   git status
   ```

3. Revisar os ultimos commits:

   ```powershell
   git log --oneline -n 10
   ```

4. Procurar arquivos sensiveis rastreados:

   ```powershell
   git ls-files
   ```

5. Confirmar que itens sensiveis estao ignorados:

   ```powershell
   git check-ignore -v .agents/ .venv/ work/ site/ normas_privadas/ normas_licenciadas/ private_norms/ .env
   ```

6. Rodar a validacao completa:

   ```powershell
   uv run black .
   uv run ruff check .
   uv run mypy src tests
   uv run pytest
   uv run mkdocs build --strict
   git diff --check
   ```

## Arquivos que nunca devem ir ao GitHub

- PDF da ABNT NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- tokens;
- senhas;
- chaves privadas;
- certificados;
- bancos locais;
- `.venv/`;
- `work/`;
- `site/`;
- caches;
- `.agents/`;
- logs e arquivos temporarios.

## GitHub privado nao e site online

Um repositorio privado no GitHub guarda codigo e documentacao para backup e
colaboracao.

Ele nao torna a interface acessivel como site. O endereco
`http://127.0.0.1:8501` funciona apenas no computador que esta executando o
Streamlit.

Colaboradores precisam clonar o repositorio e rodar localmente:

```powershell
uv sync --group dev
uv run streamlit run streamlit_app.py
```

Deploy online deve ser tratado como fase futura e separada.

## Cuidados antes de adicionar colaboradores

- Adicionar apenas pessoas que precisam acessar o codigo.
- Explicar que o repositorio e privado e nao deve ser redistribuido.
- Explicar que normas privadas/licenciadas nao podem ser enviadas ao GitHub.
- Explicar que `.env`, senhas, tokens e chaves nunca devem ser commitados.
- Combinar fluxo de branches e revisao antes de merges.
- Confirmar que colaboradores entendem que o MVP nao e ferramenta profissional
  completa.

## Estrategia de branch principal

O repositorio local ainda possui `master`.

Recomendacao tecnica para GitHub novo: usar `main` como branch principal, por
ser o padrao atual do GitHub e facilitar colaboracao futura.

Nao renomear automaticamente sem aprovacao. Antes do primeiro push, escolher uma
das opcoes:

- manter `master` como branch principal;
- renomear `master` para `main`;
- criar uma branch estavel baseada no marco `MVP Local Academico v0.1`.

Para este projeto, a recomendacao e renomear para `main` apenas quando voce
autorizar a etapa de publicacao privada.

## Comandos sugeridos para um futuro push

Os comandos abaixo sao apenas referencia. Nao executar sem aprovacao explicita.

```powershell
git status
git branch
git remote -v
git remote add origin <url-do-repositorio-privado>
git push -u origin <branch-principal>
```

Se a decisao for usar `main`, a renomeacao local tambem deve ser aprovada antes:

```powershell
git branch -m master main
```

Nenhum desses comandos deve ser executado nesta fase.
