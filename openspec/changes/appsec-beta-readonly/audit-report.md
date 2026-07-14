# AppSec Audit Report - Beta Readonly

Data: 2026-07-13
Branch auditada: `fase-22-auditoria-appsec-readonly`
Ultimo commit observado: `e361147 docs: formalizar governanca de agentes`
Modo: auditoria somente leitura, sem ataque remoto, sem correcao automatica

## 1. Resumo executivo

Esta auditoria revisou a superficie local da beta privada do EletroCopilot:
interface Streamlit, importacao/exportacao JSON, exportacao CSV, renderizacao
Markdown, session state, configuracoes locais, dependencias e documentacao de
beta. A auditoria nao acessou dados de testadores, nao atacou a beta remota e
nao alterou comportamento do produto.

Resultado geral:

- Achados confirmados: 1.
- Riscos potenciais: 3.
- Melhorias defensivas: 5.
- Itens explicitamente nao aplicaveis: 14 categorias.
- Itens nao verificaveis localmente: 5 categorias.
- Severidade critica confirmada: 0.
- Severidade alta confirmada: 0.
- Severidade media confirmada: 1.
- Severidade baixa/informativa: demais itens.

Recomendacao provisoria para beta privada: manter a beta restrita a testadores
autorizados e com dados ficticios. Antes de ampliar publico ou aceitar dados
menos controlados, priorizar neutralizacao de formulas em CSV e limites
explicitos para tamanho/quantidade de entradas.

## 2. Escopo

Incluido:

- Codigo Streamlit local em `src/eletrocopilot/presentation/streamlit/`.
- Entrada JSON local via `st.file_uploader`.
- Exportacoes JSON e CSV via `st.download_button`.
- Renderizadores Markdown em `src/eletrocopilot/infrastructure/reports/`.
- Session state e fluxo de resultados atualizados/desatualizados.
- Configuracao `.streamlit/config.toml`.
- CI, dependencias declaradas e lockfile em nivel documental/local.
- Documentos de beta, governanca de agentes e portao de aprovacao.

Fora do escopo:

- Ataque remoto contra a beta publicada.
- Varredura de rede.
- Testes de carga ou DoS.
- Acesso a dados de testadores.
- Correcao de codigo.
- Deploy, push, commit ou alteracao de configuracao remota.

## 3. Arquitetura e superficie de ataque

Estado observado:

- Aplicacao Python 3.13 com Streamlit.
- Sem API propria.
- Sem banco de dados ativo.
- Sem autenticacao propria no codigo.
- Sem pagamento, saldo, estoque, cupom ou area administrativa.
- Persistencia local apenas por JSON exportado/importado pelo usuario.
- Dados em memoria de sessao do Streamlit durante uso da interface.
- Exportacoes de resultados em CSV e Markdown renderizado na tela.
- Beta privada documentada para Streamlit Community Cloud.

Entradas influenciadas por usuario:

- Campos de texto/numericos da interface.
- Seletores de tipo de ambiente, carga e criterios de condutor.
- Arquivo JSON local importado.

Saidas influenciadas por usuario:

- JSON local exportado.
- CSVs de quadro de cargas, circuitos, correntes e materiais preliminares.
- Markdown de memorial, lista de materiais e relatorio consolidado.
- Tabelas e graficos renderizados no Streamlit.

## 4. Metodologia

Leituras obrigatorias realizadas:

- `AGENTS.md`
- `CLAUDE.md`
- `.agent/loops/security-audit.md`
- `openspec/project.md`
- `openspec/changes/appsec-beta-readonly/proposal.md`
- `openspec/changes/appsec-beta-readonly/specification.md`
- `openspec/changes/appsec-beta-readonly/design.md`
- `openspec/changes/appsec-beta-readonly/tasks.md`
- `docs/governanca-agentes.md`
- `docs/portao-aprovacao-ia.md`
- `docs/beta-remota.md`
- `docs/fase-21.md`

Comandos e tecnicas:

- Confirmacao de branch e arvore limpa.
- Busca estatica por chamadas perigosas e superficies sensiveis.
- Inspecao manual de JSON, CSV, Markdown, Flow e App Streamlit.
- Reproducao local em memoria para CSV Formula Injection.
- Verificacao de arquivos sensiveis rastreados no Git.
- Validacoes automatizadas permitidas ao final.

Nao foram executados:

- Ataques remotos.
- Scans de rede.
- Testes destrutivos.
- Escrita em codigo de produto.
- Escrita em testes ou configuracoes.

## 5. Achados confirmados

### APPSEC-001 - CSV Formula Injection em campos exportados

Situacao: confirmado.
Severidade: media.
Confianca: alta.
Categoria: CSV Formula Injection.

Descricao:

Os CSVs sao exportados com `csv.writer` e incluem campos derivados de entradas
do usuario, como nomes de ambientes, nomes de cargas e descricoes. Nao foi
observada neutralizacao de celulas iniciadas por `=`, `+`, `-`, `@`, tab ou
retorno de carro antes da escrita no CSV. Tabulacao, retorno de carro e quebra
de linha tambem devem ser tratados como prefixos perigosos, pois podem alterar a
forma como a planilha interpreta a celula.

Localizacao:

- Arquivo: `src/eletrocopilot/presentation/streamlit/csv_export.py`.
- Funcoes: `export_load_forecast_csv`, `export_circuits_csv`,
  `export_preliminary_materials_csv` e `_write_csv`.
- Linhas observadas: 45-63, 92-101, 151-162 e 201-202.

Evidencia:

- `src/eletrocopilot/presentation/streamlit/csv_export.py` usa campos como
  `item.ambiente.nome`, `carga.nome`, `item.descricao` e `item.observacao`.
- `_write_csv` usa `csv.writer(...).writerows(rows)` diretamente.
- Reproducao local em memoria:

```powershell
uv run --frozen python -c "from eletrocopilot.presentation.streamlit.csv_export import _write_csv; print(_write_csv([('=1+1','+cmd','-x','@y','normal')]).decode('utf-8-sig'))"
```

Resultado observado:

```text
=1+1;+cmd;-x;@y;normal
```

Impacto:

Ao abrir um CSV em planilha, celulas iniciadas por formula podem ser
interpretadas pelo software de planilha. O risco depende do cliente de planilha,
configuracoes locais e acao do usuario, mas e uma classe conhecida de problema
em exportacoes CSV.

Recomendacao:

Em fase propria, neutralizar todas as celulas textuais exportadas para CSV que
comecem com caracteres de formula ou prefixos perigosos, preferencialmente com
funcao centralizada e testes unitarios. Simplesmente colocar a celula entre aspas
nao neutraliza a interpretacao como formula em planilhas. A politica futura
preferencial deve usar prefixo com apostrofo ou outra estrategia
comprovadamente neutralizante; a escolha definitiva deve ser validada por testes
contra os clientes de planilha previstos.

## 6. Riscos potenciais

### APPSEC-002 - Ausencia de limites explicitos para tamanho do JSON importado

Situacao: risco potencial.
Severidade: media.
Confianca: alta.

Descricao:

A interface usa `uploaded_file.getvalue()` e o parser usa `json.loads(text)`.
Nao foi observado limite proprio de bytes, profundidade, quantidade de ambientes,
quantidade de cargas ou tamanho maximo de textos no contrato JSON da camada
Streamlit.

Localizacao:

- Arquivo: `src/eletrocopilot/presentation/streamlit/app.py`.
- Funcao: `_render_json_import`.
- Linhas observadas: 393-409.
- Arquivo: `src/eletrocopilot/presentation/streamlit/json_local.py`.
- Funcoes/classes: `JsonAmbienteModel`, `JsonProjectModel` e
  `_loads_json_payload`.
- Linhas observadas: 121-125, 169-172 e 286-291.

Mitigacoes existentes:

- `schema_version` obrigatorio.
- Pydantic v2 com `extra="forbid"`.
- Numeros positivos e finitos.
- Validacao posterior pelo fluxo de entrada.
- Importacao invalida preserva estado da interface.

Risco:

Um JSON muito grande ou muito aninhado pode consumir CPU/memoria local ou da
sessao remota. Esta auditoria nao executou teste de carga/DoS.

Recomendacao:

Definir limites explicitos antes de aceitar beta mais ampla:

- tamanho maximo do arquivo JSON;
- numero maximo de ambientes;
- numero maximo de cargas por ambiente;
- comprimento maximo de textos no contrato JSON da camada Streamlit;
- rejeicao amigavel antes de `json.loads` quando o payload exceder limite.

### APPSEC-003 - Textos de usuario aparecem em Markdown renderizado

Situacao: risco potencial.
Severidade: baixa a media.
Confianca: media.

Descricao:

O memorial, a lista de materiais e o relatorio consolidado sao renderizados com
`st.markdown(result...)`. As tabelas Markdown usam escape para pipe e quebra de
linha, mas alguns campos tambem aparecem fora de tabelas, por exemplo nome do
projeto em linha textual. Nao foi observado `unsafe_allow_html=True` no codigo de
producao, o que reduz o risco de XSS HTML direto no Streamlit.

Nao ha XSS ou execucao de JavaScript confirmada nesta auditoria. O risco
potencial esta restrito a interpretacao de Markdown fornecido pelo usuario:
links, imagens, titulos, quebras e formatacao podem alterar a apresentacao do
relatorio sem necessariamente executar codigo.

Localizacao:

- Arquivo: `src/eletrocopilot/presentation/streamlit/app.py`.
- Funcao: `_render_result`.
- Linhas observadas: 1170-1174.
- Arquivo: `src/eletrocopilot/infrastructure/reports/formatting.py`.
- Funcoes: `markdown_table` e `_escape_markdown_cell`.
- Linhas observadas: 340-352 e 384-385.
- Arquivo: `src/eletrocopilot/infrastructure/reports/consolidated_markdown.py`.
- Funcao: `_append_project_identification`.
- Linha observada: 77.

Mitigacoes existentes:

- Busca estatica nao encontrou `unsafe_allow_html=True` em producao.
- Busca estatica nao encontrou `st.html` ou `components.html` em producao.
- Tabelas usam `_escape_markdown_cell` para `|` e `\n`.
- Streamlit tende a tratar HTML em Markdown de forma restritiva quando
  `unsafe_allow_html` nao e habilitado.

Risco:

Mesmo sem HTML inseguro, Markdown pode permitir links, imagens, titulos, quebras
e formatacao visual enganosa se texto de usuario for usado como Markdown. Isso e
mais risco de integridade/apresentacao do que execucao de codigo.

Recomendacao:

Em fase propria, centralizar escape/sanitizacao para valores nao confiaveis em
Markdown, inclusive campos fora de tabelas, sem destruir a estrutura Markdown
gerada internamente pelo proprio sistema. Adicionar testes com nomes como
`[link](https://exemplo.invalid)`, `![imagem](x)`, cabecalhos e quebras de
linha.

### APPSEC-004 - Exibicao de detalhe tecnico de excecao generica

Situacao: risco potencial.
Severidade: baixa.
Confianca: media.

Descricao:

O fluxo de geracao captura `Exception` e exibe mensagem amigavel, mas tambem
mostra `str(exc)` dentro de um expander tecnico. Nao e traceback cru, mas pode
expor detalhes internos caso uma excecao inesperada contenha caminho local,
mensagem de biblioteca ou dado sensivel embutido.

Localizacao:

- Arquivo: `src/eletrocopilot/presentation/streamlit/app.py`.
- Funcao: `_render_execution`.
- Linhas observadas: 1086-1091.

Mitigacoes existentes:

- Nao foi observado `st.exception`.
- Erros de validacao sao estruturados e amigaveis.
- O app nao manipula segredos nem banco nesta fase.

Recomendacao:

Para beta ampliada, trocar detalhes tecnicos para codigo de erro resumido ou
mensagem controlada, mantendo logs seguros apenas quando houver politica clara
de log.

## 7. Melhorias defensivas

### DEF-001 - Adicionar testes negativos de CSV Formula Injection

Criar testes para exportacoes CSV com nomes de projeto, ambientes e cargas
comecando por `=`, `+`, `-`, `@`, tabulacao, retorno de carro e quebra de linha.
O teste deve falhar ate que a neutralizacao seja implementada em fase propria.

### DEF-002 - Adicionar limites de cardinalidade no contrato JSON

Mesmo com validacao de valores positivos, a aplicacao ainda precisa de limites
de quantidade para beta remota. Esses limites devem ser documentados e testados.

### DEF-003 - Adicionar politica unica de escape de Markdown

Centralizar o tratamento de texto de usuario antes de inserir em Markdown. Hoje
ha escape parcial em tabelas, mas nao uma politica unica para todo texto vindo
do usuario.

### DEF-004 - Auditar dependencias com ferramenta propria

O lockfile fixa resolucao, mas esta auditoria nao consultou banco de CVEs. Para
fase futura, usar ferramenta aprovada como `pip-audit`, `uv audit` quando
disponivel, Dependabot ou GitHub security alerts. Esta fase nao alterou
dependencias.

### DEF-005 - Checklist remoto de cabecalhos, logs e acesso

Como nao houve teste remoto, registrar checklist manual para conferir:

- repositorio privado;
- app privado;
- lista de testadores;
- logs sem dados pessoais;
- ausencia de segredos em variaveis;
- versao Python e dependencias resolvidas;
- acesso revogado ao fim da beta, se necessario.

## 8. Nao aplicavel nesta arquitetura atual

Classificados como nao aplicaveis ao estado atual do projeto:

- JWT.
- Cookies de autenticacao propria.
- Refresh token.
- Row Level Security.
- Banco multi-tenant.
- IDOR/BOLA em API propria.
- SQL Injection em fluxo ativo.
- CSRF em API propria.
- CORS de API propria.
- SSRF por URL fornecida pelo usuario.
- Upload de imagem.
- Pagamentos.
- Saldo financeiro.
- Estoque, cupom ou area administrativa.

Justificativa geral: a aplicacao atual e Streamlit, sem API propria, sem banco
ativo, sem autenticacao propria, sem pagamentos e sem busca de URLs informadas
pelo usuario.

## 9. Nao verificavel localmente nesta fase

- Configuracao real de privacidade no Streamlit Community Cloud.
- Lista real de testadores autorizados.
- Cabecalhos HTTP e protecoes da plataforma remota.
- Logs remotos e retencao de dados.
- Vulnerabilidades publicadas em dependencias no dia da execucao, pois nao foi
  usado scanner externo/CVE nesta fase.

Esses itens exigem acesso a painel, logs, configuracao remota ou ferramenta
especifica aprovada.

## 10. Matriz de cobertura

| Vetor | Resultado | Evidencia principal |
| --- | --- | --- |
| JSON schema version | Coberto | `schema_version: Literal["1.0"]` |
| JSON extra fields | Coberto | `ConfigDict(extra="forbid")` |
| JSON invalid UTF-8 | Coberto por codigo/testes | tratamento de `UnicodeDecodeError` |
| JSON tamanho maximo | Risco potencial | sem limite proprio antes de `json.loads` |
| JSON profundidade | Risco potencial | sem limite proprio de profundidade |
| Quantidade de ambientes/cargas | Risco potencial | listas sem `max_length` no JSON local |
| Texto obrigatorio | Coberto parcialmente | `JsonRequiredText` e dominio com 120 chars apos conversao |
| CSV Formula Injection | Confirmado | exportacao literal de `=`, `+`, `-`, `@` |
| Markdown injection | Risco potencial | `st.markdown(result...)` com textos de usuario |
| HTML inseguro | Sem indicio em producao | busca sem `unsafe_allow_html=True` |
| Execucao dinamica | Sem indicio em producao | busca sem `eval/exec/compile` |
| Subprocesso em producao | Sem indicio em producao | busca sem `subprocess` em `src` |
| HTTP client em producao | Sem indicio em producao | busca sem `requests/httpx` em `src` |
| Secrets no codigo | Sem indicio | busca e `git ls-files` sem secretos rastreados |
| Traceback cru | Sem indicio | busca sem `st.exception` |
| Detalhe de excecao | Risco potencial baixo | `st.code(str(exc))` |
| Session global compartilhada | Sem indicio local | estado em `st.session_state` |
| Dependencias CVE | Nao verificado localmente | scanner externo nao executado |

## 11. Scorecard

| Area | Nota provisoria | Comentario |
| --- | --- | --- |
| Segregacao de responsabilidades | Boa | Streamlit orquestra fluxo existente; motor separado |
| Validacao JSON | Boa com lacunas | schema, Pydantic e tudo-ou-nada; faltam limites |
| Exportacao CSV | Requer correcao | Formula Injection confirmada |
| Renderizacao Markdown | Aceitavel com melhoria | sem HTML inseguro; escape nao e uniforme |
| Segredos/arquivos privados | Boa | `.gitignore` cobre segredos e normas privadas |
| Exposicao remota | Nao verificavel localmente | depende do painel Streamlit Cloud |
| Prontidao para beta privada | Condicional | adequado para grupo restrito com dados ficticios |

## 12. Recomendacoes priorizadas

1. Corrigir CSV Formula Injection com neutralizacao centralizada e testes.
2. Definir limites explicitos para importacao JSON e entradas da interface.
3. Uniformizar escape/sanitizacao de Markdown para textos de usuario.
4. Reduzir detalhes tecnicos exibidos em excecoes inesperadas.
5. Adicionar auditoria de dependencias em fluxo aprovado.
6. Criar checklist remoto operacional para Streamlit Community Cloud.

Mitigacao operacional temporaria enquanto nao houver correcao:

- Nao importar JSON de fontes desconhecidas.
- Nao abrir em planilhas CSVs produzidos a partir de dados nao confiaveis.

## 13. Testes propostos para fases futuras

- CSV com ambiente `=1+1` deve exportar celula neutralizada.
- CSV com carga `+SUM(1,1)` deve exportar celula neutralizada.
- CSV com texto iniciando `@`, `-`, tab, CR e LF deve ser neutralizado.
- JSON acima do limite de bytes deve ser rejeitado antes de `json.loads`.
- JSON com mais ambientes que o limite deve ser rejeitado com mensagem amigavel.
- JSON com mais cargas por ambiente que o limite deve ser rejeitado.
- JSON com texto acima do limite deve ser rejeitado na fronteira Streamlit.
- Markdown com `[link](https://exemplo.invalid)` em nome de ambiente nao deve
  virar link clicavel no relatorio.
- Markdown com `![imagem](x)` em nome de carga nao deve virar imagem.
- Erro inesperado de fluxo nao deve expor caminho local, segredo ou traceback.

## 14. Limitacoes da auditoria

- Nao houve ataque remoto.
- Nao houve teste de carga.
- Nao houve scanner de CVE.
- Nao houve acesso a painel Streamlit Cloud.
- Nao houve acesso a logs remotos.
- Nao houve dados reais ou pessoais.
- Nao houve tentativa de burlar controles da plataforma.
- Achados potenciais dependem de validacao humana antes de virar backlog de
  correcao.

## 15. Evidencias e comandos

Comandos iniciais:

```powershell
git status --short
git branch --show-current
git diff --check
.\scripts\git-flow.ps1 verificar
```

Resultado:

- Branch: `fase-22-auditoria-appsec-readonly`.
- Arvore inicial limpa.
- `git diff --check`: sem saida.
- `git-flow.ps1 verificar`: nenhuma alteracao realizada.

Buscas estaticas relevantes:

```powershell
rg -n "unsafe_allow_html|st\.html|components\.html|eval\(|exec\(|compile\(|pickle|marshal|yaml\.load|subprocess|os\.system|shell=True|requests\.|httpx\.|urllib|socket|st\.secrets|st\.exception" src streamlit_app.py .github .streamlit
```

Resultado:

- Sem ocorrencias relevantes no codigo de producao para as chamadas acima.

Verificacao de arquivos sensiveis rastreados:

```powershell
git ls-files | Select-String -Pattern "\.pdf$|\.env$|normas_privadas|normas_licenciadas|private_norms|\.venv/|^work/|^site/|\.agents/|secrets\.toml|\.key$|\.pem$|token|password|api_key|private_key"
```

Resultado:

- Sem arquivos rastreados correspondentes aos padroes sensiveis.

Reproducao local segura de CSV:

```powershell
uv run --frozen python -c "from eletrocopilot.presentation.streamlit.csv_export import _write_csv; print(_write_csv([('=1+1','+cmd','-x','@y','normal')]).decode('utf-8-sig'))"
```

Resultado:

```text
=1+1;+cmd;-x;@y;normal
```

## 16. Confirmacao de ausencia de mudanca de produto

Esta fase criou apenas este relatorio:

- `openspec/changes/appsec-beta-readonly/audit-report.md`

Nao foram alterados:

- codigo de producao;
- testes existentes;
- configuracoes;
- dependencias;
- `pyproject.toml`;
- `uv.lock`;
- CI;
- Streamlit app;
- infraestrutura;
- documentacao existente.

Tambem nao houve:

- ataque remoto;
- varredura de rede;
- acesso a dados de testadores;
- git add;
- commit;
- merge;
- rebase;
- checkout;
- push;
- deploy.
