# Descricao

Explique claramente o que foi alterado.

## Tipo de mudanca

- [ ] Documentacao
- [ ] Testes
- [ ] Interface
- [ ] Motor de engenharia
- [ ] Relatorios
- [ ] Governanca/organizacao do repositorio
- [ ] Outro

## Escopo

Descreva o escopo da branch e o que ficou fora dela.

## Testes e validacoes

Marque o que foi executado:

- [ ] `uv run black .`
- [ ] `uv run ruff check .`
- [ ] `uv run mypy src tests`
- [ ] `uv run pytest`
- [ ] `uv run mkdocs build --strict`
- [ ] `git diff --check`
- [ ] Teste manual, quando aplicavel

## Checklist de seguranca e escopo

- [ ] Descrevi claramente o que foi alterado.
- [ ] Nao trabalhei direto na `main`.
- [ ] Rodei os testes necessarios.
- [ ] Nao subi PDF da NBR 5410.
- [ ] Nao subi normas privadas/licenciadas.
- [ ] Nao subi `.env`, senha, token, chave ou arquivo pessoal.
- [ ] Nao subi `.venv`, `work`, `site`, caches ou logs.
- [ ] Nao implementei PDF, IA, banco, login, deploy, disjuntores, queda de tensao, DR, DPS, eletrodutos ou cabos finais sem fase aprovada.
- [ ] Se alterei motor, calculo ou norma, expliquei o motivo e os testes.
- [ ] Atualizei documentacao quando necessario.
- [ ] Mantive mudancas pequenas e revisaveis.

## Impacto tecnico

Se a mudanca afeta motor, calculo, norma, seguranca ou relatorios, explique os
riscos e mitigacoes.

## Observacoes para revisao

Inclua pontos que o revisor deve conferir com mais cuidado.

