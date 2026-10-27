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

## Estado conferido e configuração esperada

A visibilidade do código no GitHub e o compartilhamento do aplicativo no
Streamlit são configurações independentes.

Conferência operacional em 26/10/2026 (America/Sao_Paulo):

- a API do GitHub informa repositório privado e branch padrão `main`;
- a branch `main` foi informada como não protegida; a consulta de rulesets
  retornou restrição do plano atual. Não houve alteração de permissões;
- a beta abriu em `https://eletrocopilot-beta.streamlit.app` sem apresentar
  tela de login na sessão de teste e exibiu os avisos acadêmicos. Essa
  observação não confirma a configuração de compartilhamento no painel;
- a CI #178 passou na `main` no commit
  `146d6cbb96c7951c70581639e815ede42af1570d`. O commit implantado no Streamlit
  ainda não foi confirmado.

Conferir no painel administrativo antes de registrar o deploy como validado:

- repositório associado: `rafaelrodriguesdam-png/eletrocopilot`;
- branch esperada: `main`;
- arquivo principal esperado: `streamlit_app.py`;
- versão esperada do Python: `3.13`;
- commit efetivamente implantado e horário da implantação;
- configuração de compartilhamento e eventuais usuários autorizados;
- ausência de secrets desnecessários, sem copiar valores para registros ou capturas.

Os itens acima são verificações pendentes do painel, não configurações remotas
já confirmadas. O acesso ao código privado não determina quem pode abrir a beta.

## Pós-deploy

1. abrir a URL da beta;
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
