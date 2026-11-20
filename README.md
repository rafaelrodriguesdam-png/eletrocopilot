# EletroCopilot

Assistente técnico para apoiar a organização de projetos elétricos residenciais.

O EletroCopilot é um MVP acadêmico. Ele não substitui validação profissional e
não declara conformidade completa com a ABNT NBR 5410.

Este repositório privado no GitHub armazena o código e a documentação.
A interface roda localmente e também está publicada como beta acadêmica no
Streamlit Community Cloud. O compartilhamento da beta é administrado
separadamente do acesso ao repositório.

```text
https://eletrocopilot-beta.streamlit.app
```

Use somente dados fictícios. A publicação não transforma o MVP em projeto
executivo nem em declaração de conformidade normativa.

## Status atual

O projeto possui uma interface Streamlit multipágina, disponível localmente
e na beta acadêmica, com as seguintes funções.

- cadastro de projeto, ambientes e cargas específicas;
- edição e remoção de ambientes e cargas específicas;
- botão `Carregar exemplo residencial`;
- seção de modo apresentação para demonstração acadêmica local;
- exportação e importação local de dados de entrada em JSON, com confirmação
  e backup ao substituir um projeto existente;
- exportação CSV simples para quadro de cargas, circuitos, correntes e materiais
  preliminares;
- gráficos simples no Streamlit para potência e corrente;
- previsão de iluminação;
- previsão de tomadas de uso geral;
- soma de TUE/cargas específicas;
- divisão lógica inicial de circuitos;
- correntes de referência e correntes conforme as ligações manuais 1F+N e 2F
  suportadas;
- estimativa acadêmica de queda de tensão no trecho por circuito, com percurso,
  parâmetros declarados, confirmação das hipóteses e memória separada;
- CSV próprio dessa estimativa no painel de queda, com entradas efetivas,
  estados de disponibilidade e critério opcional declarado;
- sistema de alimentação, plano manual de ligações e sugestão de balanceamento
  para circuitos elegíveis, com aplicação mediante confirmação;
- memorial de cálculo preliminar, com download em PDF em Relatórios e exportação;
- levantamento preliminar de pontos, cargas e circuitos;
- relatório preliminar do projeto elétrico em Markdown;
- identificação visual de beta para testadores;
- bloqueio de condutores sem dados oficiais/licenciados parametrizados.

Ainda não há:

- IA;
- banco de dados;
- login;
- disjuntores;
- queda acumulada da instalação e cálculo trifásico de queda;
- DR, DPS ou eletrodutos;
- diagrama unifilar ou planta elétrica;
- seleção final de cabos.

A revisão da exportação CSV foi encerrada no escopo acadêmico. Os quatro
downloads foram conferidos por teclado no computador e o usuário confirmou
que os arquivos baixaram e abriram no celular.
[Registro da revisão CSV-03](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/70)

As próximas etapas do projeto estão no [roadmap](docs/roadmap.md).
O teste dirigido da estimativa está no [roteiro de queda](docs/qa-queda-tensao.md).
O download próprio segue o [contrato CSV de queda](docs/csv-queda-tensao.md).

## Filosofia técnica

A IA nunca deve executar cálculos de engenharia.

Quando a IA for adicionada futuramente, ela deverá atuar apenas em interpretação
de linguagem natural, organização de dados e explicação de resultados. Toda a
matemática permanece em algoritmos determinísticos em Python.

## Como rodar localmente

Requisitos:

- Python 3.13 ou superior;
- `uv`;
- PowerShell ou terminal equivalente.

Entre na pasta do projeto:

```powershell
cd "<pasta-do-repositorio>"
```

Instale as dependências:

```powershell
uv sync --group dev
```

Rode os testes:

```powershell
uv run pytest
```

Abra a interface:

```powershell
uv run streamlit run streamlit_app.py
```

Acesse no navegador:

```text
http://127.0.0.1:8501
```

Esse endereço funciona no próprio computador que está rodando o Streamlit. Ele
não é um deploy online.

## Demonstração rápida

Na interface:

1. Abra `Exemplos e demonstração`.
2. Clique em `Carregar exemplo residencial`.
3. Clique em `Gerar resultados do projeto`.
4. Navegue pelas abas `Previsão`, `Gráficos`, `Circuitos`, `Condutores`,
   `Memorial`, `Materiais` e `Relatório`.

Também é possível exportar os dados de entrada em `eletrocopilot-projeto.json`
e importar esse arquivo depois. O JSON local não é banco de dados e não salva
resultados calculados, PDFs, normas, senhas ou tabelas normativas.

Depois de gerar resultados válidos, use os botões `Baixar quadro de cargas CSV`,
`Baixar circuitos CSV`, `Baixar correntes de referência CSV` e `Baixar materiais CSV` para
exportar as tabelas. O CSV de correntes contém os valores de referência da
geração dos resultados e não inclui as correntes calculadas pelo plano manual
de ligações, exibidas em Circuitos e fases.

A configuração do projeto desativa o download e a cópia
nativos das tabelas, inclusive nas visualizações tabulares dos gráficos.
Essa opção não restringe o acesso aos dados exibidos.

## Documentação

Documentos úteis:

- `docs/releases/mvp-local-v0-1.md`;
- `docs/github-privado.md`;
- `docs/preparacao-repositorio.md`;
- `docs/pre-push-github.md`;
- `docs/pos-push-github.md`;
- `docs/colaboracao-privada.md`;
- `docs/governanca-colaboradores.md`;
- `docs/templates-github.md`;
- `docs/protecao-main-pr.md`;
- `docs/backlog-priorizacao.md`;
- `docs/fluxo-git-automatizado.md`;
- `docs/ci.md`;
- `docs/governanca-agentes.md`;
- `docs/portao-aprovacao-ia.md`;
- `docs/beta-remota.md`;
- `docs/roteiro-testadores-beta.md`;
- `docs/modelo-feedback-beta.md`;
- `docs/checklist-deploy-streamlit.md`;
- `docs/json-local.md`;
- `docs/adrs/index.md`;
- `docs/como-rodar.md`;
- `docs/apresentacao-local.md`;
- `docs/demo-roteiro.md`;
- `docs/checklist-ensaio-final.md`;
- `docs/resumo-para-grupo.md`;
- `docs/roadmap.md`;
- `docs/baseline-mvp-pos-fase-23j.md`;
- `docs/matriz-normativa.md`;
- `docs/casos-referencia/REF-HOUSE-PEDRO-RAFAEL-001.md`.

Para abrir a documentação local:

```powershell
uv run mkdocs serve
```

## Qualidade

Comandos principais:

```powershell
uv run black .
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run mkdocs build --strict
```

O repositorio tambem possui um workflow minimo de GitHub Actions que executa
esses checks em `push` e `pull_request` para `main`. Isso e apenas validacao
automatica; nao faz deploy nem publica a interface.

## Governanca de agentes

O desenvolvimento assistido por IA usa `AGENTS.md` como fonte principal de
instrucoes, OpenSpec em modo piloto e loops supervisionados em `.agent/loops/`.
Agentes nao podem executar Git de escrita, deploy ou integracao sem autorizacao
humana explicita.

## Fluxo Git local

Para reduzir comandos manuais repetitivos, existe um helper PowerShell seguro:

```powershell
.\scripts\git-flow.ps1 verificar
.\scripts\git-flow.ps1 finalizar -Mensagem "feat: descricao da fase"
.\scripts\git-flow.ps1 integrar
```

Ele pede uma confirmacao em `finalizar` e uma confirmacao em `integrar`, sem
opcao para pular testes ou executar em modo silencioso. O manual detalhado esta
em `docs/fluxo-git-automatizado.md`.

## Licença

MIT.
