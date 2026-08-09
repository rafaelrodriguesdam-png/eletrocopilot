# Integracao continua

O EletroCopilot usa um workflow minimo de GitHub Actions para validar qualidade
do codigo no repositorio publico.

## O que o CI faz

O workflow `CI` executa os gates de qualidade do projeto usados localmente:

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

## Reprodutibilidade e pinagem

As dependencias Python continuam sincronizadas a partir do uv.lock com uv sync --frozen.

A partir da Fase 22C.3, as Actions externas sao referenciadas por SHA completo
e o CI declara explicitamente a versao do uv. Mudancas nessas referencias
devem ser deliberadas, revisadas e validadas em Pull Request.

Isso reduz variacao silenciosa, mas nao torna o ambiente totalmente reproduzivel:
a imagem hospedada do runner e a versao patch do Python ainda podem evoluir.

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
