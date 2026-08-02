# Integracao continua

O EletroCopilot usa um workflow minimo de GitHub Actions para validar qualidade
do codigo no repositorio publico.

## O que o CI faz

O workflow `CI` executa os mesmos checks usados localmente:

```powershell
uv sync --frozen --group dev
uv run --frozen python -c "import streamlit_app"
uv run black . --check
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run mkdocs build --strict
```

O primeiro comando sincroniza o ambiente com `uv.lock` sem atualizar a resolucao
de dependencias. O segundo comando e um smoke test: ele confirma que o
entrypoint `streamlit_app.py` pode ser importado sem iniciar servidor real e sem
depender de `requirements.txt`.

Se qualquer comando falhar, o workflow falha.

## Quando ele roda

O workflow roda automaticamente em:

- `push` para `main`;
- `pull_request` com destino `main`.

## O que ele nao faz

GitHub Actions nao torna a interface Streamlit um site online. Nesta fase, o CI
nao faz deploy, nao publica documentacao, nao publica artefatos, nao configura
GitHub Pages, nao cria release e nao usa secrets.

## Recomendacao de uso

Antes de commit ou Pull Request, continue rodando os checks localmente. O CI e
uma segunda validacao automatica, nao substitui revisao tecnica nem teste manual
quando a mudanca afetar a interface.
