# EletroCopilot

Assistente técnico para apoiar a organização de projetos elétricos residenciais.

O EletroCopilot é um MVP acadêmico. Ele não substitui validação profissional e
não declara conformidade completa com a ABNT NBR 5410.

Este repositório é privado. A interface Streamlit pode ser executada
localmente seguindo as instruções abaixo.

Use somente dados fictícios. O uso do MVP não o transforma em projeto executivo
nem em declaração de conformidade normativa.

## Status atual

O projeto possui uma interface Streamlit multipágina executada localmente, com:

- cadastro de projeto, ambientes e cargas específicas;
- edição e remoção de ambientes e cargas específicas;
- botão `Carregar exemplo residencial`;
- seção de modo apresentação para demonstração acadêmica local;
- exportação e importação local de dados de entrada em JSON;
- exportação CSV simples para quadro de cargas, circuitos, correntes e materiais
  preliminares;
- gráficos simples no Streamlit para potência e corrente;
- previsão de iluminação;
- previsão de tomadas de uso geral;
- soma de TUE/cargas específicas;
- divisão lógica inicial de circuitos;
- corrente por circuito;
- configuração explícita do sistema de alimentação e plano manual de ligações;
- métricas descritivas de corrente por fase;
- sugestão determinística para circuitos elegíveis, com confirmação humana
  antes de aplicar;
- comparação antes/depois por fase identificada como soma de magnitudes
  estimadas, sem interpretação fasorial;
- memorial de cálculo inicial;
- levantamento preliminar de pontos, cargas e circuitos;
- relatório preliminar do projeto elétrico em Markdown;
- identificacao visual de beta para testadores;
- bloqueio de condutores sem dados oficiais/licenciados parametrizados.

Ainda não há:

- PDF;
- IA;
- banco de dados;
- login;
- disjuntores;
- queda de tensão;
- corrente conforme ligação trifásica;
- DR, DPS ou eletrodutos;
- diagrama unifilar ou planta elétrica;
- seleção final de cabos.

## Filosofia técnica

A IA nunca deve executar cálculos de engenharia.

Quando a IA for adicionada futuramente, ela deverá atuar apenas em interpretação
de linguagem natural, organização de dados e explicação de resultados. Toda a
matemática permanece em algoritmos determinísticos em Python.

## Como rodar localmente

Requisitos:

- Python 3.13 (versão usada na CI atual);
- `uv`;
- PowerShell ou terminal equivalente.

Entre na pasta do projeto:

```powershell
cd "<pasta-do-repositorio>"
```

Instale as dependências:

```powershell
uv sync --frozen --group dev
```

Rode os testes:

```powershell
uv run --frozen pytest
```

Abra a interface:

```powershell
uv run --frozen streamlit run streamlit_app.py
```

Acesse no navegador:

```text
http://127.0.0.1:8501
```

Esse endereço funciona no próprio computador que está rodando o Streamlit. Ele
não é um deploy online.

## Demonstração rápida

Na interface, abra `Exemplos e demonstração`, carregue o exemplo residencial,
gere os resultados e use o menu lateral para navegar pelas páginas.

Também é possível exportar os dados de entrada em `eletrocopilot-projeto.json`
e importar esse arquivo depois. O JSON local não é banco de dados e não salva
resultados calculados, PDFs, normas, senhas ou tabelas normativas.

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
- `docs/fase-24e.md`;
- `docs/fase-24f.md`;
- `docs/fase-24g.md`;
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
