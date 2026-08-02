# Checklist manual de deploy Streamlit

## Antes de publicar

- confirmar que a fase foi aprovada;
- confirmar integração na `main`;
- confirmar CI aprovado;
- confirmar árvore local limpa;
- confirmar ausência de normas licenciadas, `.env`, `secrets.toml`, tokens,
  `.venv/`, `site/`, `work/`, caches e arquivos pessoais;
- confirmar `pyproject.toml` e `uv.lock`;
- executar:

```powershell
uv run --frozen streamlit run streamlit_app.py
```

## Configuração atual

- repositório: público;
- branch: `main`;
- arquivo principal: `streamlit_app.py`;
- Python: `3.13`;
- URL: `https://eletrocopilot-beta.streamlit.app`;
- privacidade: pública;
- secrets: vazio, salvo necessidade futura formalmente aprovada.

## Pós-deploy

1. abrir a URL pública;
2. confirmar aviso de beta acadêmica;
3. confirmar orientação para dados fictícios;
4. carregar exemplo residencial;
5. gerar resultados;
6. verificar circuitos, gráficos e correntes;
7. exportar JSON;
8. importar JSON;
9. baixar CSV;
10. abrir memorial, materiais e relatório;
11. alterar entrada e confirmar resultados desatualizados;
12. gerar novamente;
13. testar tela móvel ou estreita;
14. verificar logs;
15. confirmar Python e Streamlit resolvidos;
16. confirmar ausência de traceback ou detalhe interno;
17. registrar commit testado e horário;
18. confirmar que o app não promete conformidade integral.

## Reversão

Em caso de falha crítica:

- suspender ou tornar o app privado;
- registrar evidências sanitizadas;
- corrigir em branch separada;
- validar localmente e no CI;
- publicar novamente somente após revisão.
