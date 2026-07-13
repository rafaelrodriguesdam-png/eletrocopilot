# Beta remota privada

Este documento registra e orienta a beta remota privada do EletroCopilot. Esta
fase nao executa deploy e nao substitui revisao tecnica antes de futuras
publicacoes ou correcoes.

Estado atual: **beta privada publicada, com acesso restrito a testadores
autorizados**.

## Plataforma

A plataforma usada para a beta privada e o Streamlit Community Cloud.

Configuracao registrada:

- repositorio privado do EletroCopilot;
- branch: `main`;
- arquivo principal: `streamlit_app.py`;
- Python: `3.13`, selecionado manualmente nas configuracoes avancadas;
- privacidade: privada;
- acesso restrito a testadores selecionados.

O GitHub privado continua sendo repositorio de codigo. Ele nao e, sozinho, um
site online.

## Dependencias

Arquivos oficiais de dependencias:

- `uv.lock`;
- `pyproject.toml`.

`pyproject.toml` declara as dependencias do projeto. `uv.lock` fixa a resolucao
reproduzivel e e a fonte esperada para a instalacao no Streamlit Community
Cloud.

`requirements.txt` foi removido para evitar resolucao divergente. A confirmacao
de que o Community Cloud usou `uv.lock` deve ser feita nos logs da beta
publicada e de futuras publicacoes, junto da verificacao de Python 3.13 e da
versao resolvida do Streamlit.

Nao ha `packages.txt`, pois a aplicacao nao exige pacote externo de sistema
nesta fase.

## Estados do deploy

- **Preparado para publicacao**: codigo e documentacao revisados, mas ainda sem
  app remoto validado.
- **Publicado**: deploy iniciado e URL criada, ainda com validacoes funcionais
  pendentes.
- **Validado**: smoke remoto, logs, versoes, exemplo, JSON, CSV, graficos,
  relatorios e estado `Desatualizados` testados.

Estado atual: **beta privada publicada, com acesso restrito a testadores
autorizados**.

## Estado, sessao e privacidade

O MVP nao possui banco remoto. Os dados ficam na sessao do usuario enquanto o
app esta aberto.

Orientacoes:

- recarregar a pagina ou perder a sessao pode apagar dados nao exportados;
- exportar JSON antes de encerrar quando quiser preservar um teste;
- importar JSON carrega somente dados de entrada;
- JSON nao salva resultados, relatorios renderizados, PDF, norma, senha, token
  ou cache;
- nao inserir dados pessoais ou projetos reais.

## Avisos aos testadores

A interface deve mostrar:

- `Versao beta para testes`;
- orientacao para usar somente dados ficticios;
- aviso de que os resultados sao preliminares;
- aviso de que o sistema nao substitui validacao profissional;
- aviso de que a NBR 5410 completa nao esta implementada.

## Limites da beta

A beta nao entrega:

- PDF;
- IA;
- banco de dados;
- login proprio;
- deploy automatico;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos.

## Comando local de referencia

Para reproduzir, validar ou corrigir localmente antes de uma nova publicacao:

```powershell
uv run --frozen streamlit run streamlit_app.py
```

Esse comando deve ser executado na raiz do repositorio.

## Reversao ou suspensao da beta publicada

Se uma beta publicada apresentar problema critico, o responsavel deve:

1. Remover ou pausar o compartilhamento com testadores.
2. Registrar URL, horario, commit testado e erro observado.
3. Reproduzir localmente com `uv run streamlit run streamlit_app.py`.
4. Abrir issue interna com severidade.
5. Corrigir em branch propria.
6. Validar localmente e no CI.
7. Publicar novamente apenas depois da revisao.
