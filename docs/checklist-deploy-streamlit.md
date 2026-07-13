# Checklist manual de deploy Streamlit

Este checklist e para uso futuro pelo responsavel. A Fase 20 nao executa deploy,
nao acessa contas externas e nao altera configuracoes do GitHub ou do Streamlit
Community Cloud.

## Antes de publicar

- Confirmar que a revisao da fase foi aprovada.
- Confirmar que a branch foi integrada na `main`.
- Confirmar que o CI passou no GitHub.
- Confirmar que a arvore local esta limpa.
- Confirmar que nao ha PDF de norma, `.env`, `secrets.toml`, token, senha,
  chave, cache, `site/`, `.venv/`, `work/` ou `.agents/` versionados.
- Confirmar que `pyproject.toml` e `uv.lock` estao versionados.
- Confirmar que `requirements.txt` nao e usado como fallback de dependencias.
- Confirmar que o app roda localmente com:

```powershell
uv run --frozen streamlit run streamlit_app.py
```

## Campos de configuracao

- Repositorio: repositorio privado do EletroCopilot.
- Branch: `main`.
- Arquivo principal: `streamlit_app.py`.
- Versao de Python: selecionar manualmente `3.13` nas configuracoes avancadas.
- URL/subdominio: definir manualmente.
- Privacidade: privada.
- Lista de testadores convidados: preencher manualmente, sem salvar e-mails reais
  neste repositorio.
- Commit da versao testada: registrar manualmente.

## Pos-deploy

1. Abrir o app publicado.
2. Confirmar que `Versao beta para testes` aparece.
3. Carregar exemplo residencial.
4. Gerar resultados.
5. Verificar graficos.
6. Exportar JSON.
7. Importar JSON.
8. Baixar CSV.
9. Abrir memorial, materiais e relatorio.
10. Alterar um dado e confirmar `Desatualizados`.
11. Gerar novamente.
12. Testar tela movel ou estreita.
13. Verificar logs.
14. Confirmar nos logs que Python 3.13 foi usado.
15. Confirmar nos logs a versao do Streamlit resolvida por `uv.lock`.
16. Confirmar ausencia de traceback.
17. Registrar URL e commit testado.
18. Convidar somente testadores selecionados.

## Estados do deploy

- **Preparado para publicacao**: codigo e documentacao revisados, mas ainda sem
  app remoto validado.
- **Publicado**: deploy iniciado e URL criada, ainda com validacoes funcionais
  pendentes.
- **Validado**: smoke remoto, logs, versoes, exemplo, JSON, CSV, graficos,
  relatorios e estado `Desatualizados` testados.

Enquanto este checklist nao for executado no Community Cloud, o estado correto e
**preparado para publicacao manual apos revisao**.

## Reversao

Se houver falha critica:

- remover o compartilhamento com testadores;
- registrar evidencias;
- abrir issue interna;
- corrigir em branch separada;
- validar novamente localmente e no CI;
- publicar nova versao somente apos revisao.
