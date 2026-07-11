# MVP Local Academico v0.1

## Nome da versao

MVP Local Academico.

## Objetivo da versao

Esta versao congela uma entrega local e demonstravel do EletroCopilot para
apresentacao academica.

O objetivo e mostrar o fluxo principal do produto: cadastro de dados, execucao
de calculos deterministicos ja implementados, rastreabilidade tecnica,
resultados em tela e relatorios em Markdown.

Esta versao nao e uma ferramenta profissional completa e nao declara
conformidade integral com a ABNT NBR 5410.

## Funcionalidades incluidas

- Interface Streamlit local.
- Cadastro de dados basicos do projeto.
- Tensao padrao do projeto.
- Cadastro de ambientes com area e perimetro.
- Cadastro simples de TUE/cargas especificas.
- Botao `Carregar exemplo residencial`.
- Previsao de iluminacao.
- Previsao de tomadas de uso geral.
- Agregacao de TUE/cargas especificas.
- Divisao logica inicial de circuitos.
- Corrente aparente por circuito.
- Preparacao de criterios de condutores para rastreabilidade.
- Bloqueio de condutores sem dados oficiais/licenciados parametrizados.
- Memorial de calculo inicial em Markdown.
- Lista de materiais preliminar em Markdown.
- Relatorio consolidado em Markdown.
- Dados de demonstracao residencial.
- Roteiro e checklist para apresentacao local.
- Testes automatizados unitarios, de integracao e snapshots.

## Fora do escopo desta versao

Esta versao nao implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticacao ou SaaS;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas.

## Limitacoes tecnicas

- A interface roda localmente com Streamlit.
- `http://127.0.0.1:8501` funciona apenas no computador que executa o servidor.
- GitHub privado guarda o codigo, mas nao publica a interface como site online.
- A lista de materiais e preliminar e nao deve ser usada como lista final de
  compra.
- O dimensionamento de condutores permanece bloqueado sem parametrizacao
  oficial/licenciada.
- Disjuntores e queda de tensao ainda nao foram implementados.
- A referencia normativa adotada para o MVP e ABNT NBR 5410:2004, versao
  corrigida de 2008, sem copiar tabelas completas ou documentos licenciados no
  repositorio.

## Como executar localmente

Na pasta do projeto:

```powershell
uv sync --group dev
uv run streamlit run streamlit_app.py
```

Depois abra:

```text
http://127.0.0.1:8501
```

Para validar antes da apresentacao:

```powershell
uv run pytest
```

## Como demonstrar

1. Abrir a interface local.
2. Clicar em `Carregar exemplo residencial`.
3. Clicar em `Gerar resultados do projeto`.
4. Mostrar as abas `Previsao`, `Circuitos`, `Condutores`, `Memorial`,
   `Materiais` e `Relatorio`.
5. Explicar que condutores permanecem pendentes sem dados oficiais/licenciados.
6. Explicar que PDF, IA, banco, login, deploy online, disjuntores e queda de
   tensao ainda nao existem no MVP.

## Riscos conhecidos

- Risco de o publico interpretar o MVP como ferramenta profissional completa.
- Risco de confundir interface local com site publicado.
- Risco de confundir GitHub privado com deploy online.
- Risco de interpretar a lista de materiais preliminar como lista final de
  compra.
- Risco de ignorar que condutores, disjuntores e queda de tensao ainda precisam
  de fases proprias.

## Proximos passos recomendados

- Congelar esta versao para apresentacao.
- Coletar feedback do professor, colegas e grupo.
- Registrar duvidas como tarefas futuras.
- Manter qualquer evolucao tecnica em fases separadas.
- Priorizar, em fases futuras, governanca de dados oficiais/licenciados,
  protecoes, queda de tensao, PDF, persistencia e eventual IA explicativa.

IA futura deve continuar limitada a interpretacao, organizacao e explicacao.
Calculos de engenharia devem permanecer em algoritmos deterministicos.
