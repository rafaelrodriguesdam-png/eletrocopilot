# Fase 14 - Edicao e Remocao de Ambientes e Cargas na Interface

## Objetivo

Melhorar a usabilidade da interface Streamlit permitindo editar e remover
ambientes e cargas especificas/TUE ja cadastrados.

Esta fase altera apenas a camada de apresentacao e helpers testaveis de entrada.
O motor de engenharia, os calculos e as regras normativas permanecem
inalterados.

## Arquivos alterados

- `src/eletrocopilot/presentation/streamlit/app.py`;
- `src/eletrocopilot/presentation/streamlit/flow.py`;
- `src/eletrocopilot/presentation/streamlit/__init__.py`;
- `tests/unit/presentation/test_streamlit_flow.py`;
- `tests/unit/presentation/test_streamlit_demo.py`;
- `docs/interface-qa.md`;
- `docs/roadmap.md`;
- `mkdocs.yml`.

## Funcionalidades adicionadas

Foram adicionadas na interface:

- edicao de ambiente cadastrado;
- cancelamento de edicao de ambiente;
- remocao de ambiente especifico;
- remocao automatica das cargas associadas ao ambiente removido;
- edicao de carga especifica/TUE cadastrada;
- cancelamento de edicao de carga;
- remocao de carga especifica/TUE;
- mensagens amigaveis para edicao, remocao e cancelamento.

## Decisoes tecnicas

A edicao e remocao foram implementadas sobre `st.session_state`, sem banco de
dados e sem persistencia em arquivo.

A camada Streamlit nao calcula regras eletricas. Ela apenas:

- coleta dados;
- permite editar/remover dados de entrada;
- chama helpers testaveis;
- chama o fluxo deterministico existente para gerar resultados.

As operacoes testaveis ficaram em `flow.py`:

- `add_streamlit_environment`;
- `replace_streamlit_environment`;
- `remove_streamlit_environment`;
- `replace_streamlit_load`;
- `remove_streamlit_load`.

Essas funcoes validam indices e dados antes de devolver uma nova tupla de
ambientes. A interface apenas aplica o retorno ao `session_state`.

## Fluxo de uso

1. Cadastrar ambientes normalmente ou carregar o exemplo residencial.
2. Selecionar um ambiente em `Editar ou remover ambiente cadastrado`.
3. Clicar em `Editar ambiente selecionado` para preencher o formulario com os
   dados atuais.
4. Alterar nome, tipo, area ou perimetro.
5. Clicar em `Salvar alteracoes` ou `Cancelar edicao`.
6. Para remover, selecionar o ambiente e clicar em `Remover ambiente selecionado`.
7. Para cargas, selecionar a carga em `Cargas especificas cadastradas`.
8. Clicar em `Editar carga selecionada` ou `Remover carga selecionada`.
9. Gerar resultados normalmente.

## Testes adicionados

Os testes cobrem:

- adicionar ambiente valido;
- remover ambiente especifico;
- editar ambiente sem duplicar;
- rejeitar indice invalido;
- editar carga especifica;
- remover carga especifica;
- manter multiplas cargas corretamente;
- gerar resultados apos edicao;
- gerar resultados apos remocao;
- manter o exemplo residencial valido apos operacoes de edicao;
- preservar ausencia de PDF, IA, banco, login, deploy, disjuntores e queda de
  tensao na camada Streamlit.

## Limites preservados

Esta fase nao implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticacao ou SaaS;
- deploy online;
- salvar/carregar JSON;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas;
- novos calculos eletricos.

## Proxima recomendacao

A proxima fase recomendada e a Fase 15: salvar e carregar projeto em JSON local,
mantendo validacao dos dados carregados e sem introduzir banco de dados.

