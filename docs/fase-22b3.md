# Fase 22B.3 - Protecao de textos nos relatorios Markdown

## Objetivo

Mitigar exclusivamente o APPSEC-003, identificado como risco potencial de
interpretacao Markdown de textos fornecidos pelo usuario nos relatorios.

Nao foi confirmada execucao de JavaScript nem XSS. O risco tratado nesta fase e
a possibilidade de nomes de projeto, ambientes, cargas ou textos derivados
alterarem a apresentacao dos documentos Markdown por meio de links, imagens,
titulos, listas, tabelas, HTML inline, entidades ou enfase.

## Decisao tecnica

A protecao foi aplicada na camada `infrastructure/reports`, no momento de gerar
Markdown. Essa escolha preserva o texto original no dominio, nos DTOs e no JSON
local, e evita alterar calculos ou persistencia.

A politica central fica em:

- `escape_markdown_user_text`;
- `escape_markdown_inline_text`;
- `escape_markdown_table_cell`.

As funcoes de contexto reutilizam a mesma politica base para evitar divergencia
entre listas, textos inline e tabelas.

## Tratamento de quebras e caracteres especiais

Textos fornecidos pelo usuario sao exibidos como conteudo literal:

- tabulacoes, CRLF, CR e LF viram espaco simples;
- quebras de linha de usuario nao geram `<br>`;
- links e imagens Markdown sao neutralizados;
- titulos, listas e blockquotes nao criam blocos Markdown;
- pipes nao criam colunas extras em tabelas;
- enfase, codigo inline e strikethrough nao sao ativados;
- `<`, `>` e `&` sao convertidos para representacao literal segura.

## Microcorrecao 22B.3a - autolinks residuais

A validacao remota inicial da beta confirmou que imagens, headings e tabelas
fornecidos pelo usuario nao eram interpretados como estrutura ativa. Porem,
URLs continuas ainda podiam aparecer como texto azul, sublinhado e clicavel por
reconhecimento automatico do renderer Markdown do Streamlit.

A primeira tentativa usou escape explicito de pontuacao no Markdown-fonte
(`https\://`, `www\.` e `usuario\@`). A validacao remota posterior mostrou que
essa estrategia ainda era interpretada pelo Streamlit como link clicavel.

## Microcorrecao 22B.3b - correcao comprovada localmente

Antes de alterar a producao, foram testadas localmente alternativas em uma
pagina Streamlit temporaria, com inspecao do DOM e clique:

- `https&#58;//exemplo.invalid` continuou virando link;
- `https:&#47;&#47;exemplo.invalid` continuou virando link;
- `www&#46;exemplo.invalid` continuou virando link;
- `usuario&#64;exemplo.invalid` continuou virando link;
- a estrategia anterior com barra invertida tambem continuou virando link;
- envolver somente o token URL/e-mail em codigo inline removeu o link.

A politica central passou a envolver apenas o trecho perigoso em `code span`:

- `https://exemplo.invalid` vira `` `https://exemplo.invalid` ``;
- `http://exemplo.invalid` vira `` `http://exemplo.invalid` ``;
- `www.exemplo.invalid` vira `` `www.exemplo.invalid` ``;
- `usuario@exemplo.invalid` vira `` `usuario@exemplo.invalid` ``;
- `[clique](https://exemplo.invalid)` vira
  `` \[clique\](`https://exemplo.invalid`) ``.

Essa decisao preserva o texto copiavel e legivel, neutraliza o autolink no
Streamlit local, funciona em texto inline e tabelas, nao usa caracteres
invisiveis, nao usa HTML/JavaScript e nao altera dominio, JSON ou motor de
engenharia.

APPSEC-003 permanece dependente de nova validacao remota da beta antes de ser
considerado totalmente mitigado.

## Revisao humana da 22B.3b - ordem de processamento

A revisao humana identificou um problema bloqueante na primeira implementacao
da 22B.3b: URLs e e-mails eram envolvidos em codigo inline depois do escape
Markdown. Isso podia colocar barras invertidas dentro do `code span`, por
exemplo em `_`, `*`, `#` e `~`, ou quebrar o delimitador quando o token continha
crase.

A ordem corrigida e:

1. normalizar espacos e quebras;
2. localizar URLs e e-mails no texto normalizado original;
3. escapar Markdown/HTML somente nos segmentos comuns;
4. envolver os tokens originais em `code span` seguro;
5. neutralizar prefixos de listas numeradas ou com `-`/`+` sem escapar as
   crases geradas pelo sistema.

O delimitador de codigo inline e escolhido conforme o token: se o token contem
uma sequencia de crases, o sistema usa uma sequencia maior como delimitador.
Assim, `` https://exemplo.invalid/a`b `` e renderizado com duas crases externas,
preservando o texto visual sem exibir crases artificiais.

A prova Streamlit local foi repetida com:

- `usuario_nome@exemplo.invalid`;
- `https://exemplo.invalid/a_b`;
- `https://exemplo.invalid?a=1&b=2`;
- `` https://exemplo.invalid/a`b ``.

Em texto comum e tabela, o DOM renderizado exibiu um elemento `<code>`, nenhum
`<a>`, texto visual preservado, ausencia de barras extras, ausencia de crases
artificiais e nenhum popup ou navegacao ao clicar.

## Relatorios cobertos

Foram cobertos os renderizadores atuais:

- memorial descritivo e de calculo preliminar;
- levantamento preliminar de pontos, cargas e circuitos;
- relatorio preliminar consolidado.

Campos protegidos incluem nomes de projeto, ambientes, cargas especificas,
descricoes derivadas de cargas, observacoes de itens preliminares e trechos do
Calculation Ledger que podem conter nomes fornecidos pelo usuario.

## O que nao mudou

Esta fase nao alterou:

- motor de engenharia;
- dominio;
- DTOs;
- schema JSON;
- importacao ou exportacao JSON;
- CSV;
- graficos;
- interface Streamlit;
- calculos eletricos;
- regras normativas;
- dependencias;
- CI;
- deploy.

Tambem nao houve alteracao no relatorio de auditoria AppSec original.

## Testes

Foram adicionados testes unitarios da politica central com saidas esperadas
completas para texto normal, vazio, links, imagens, headings, blockquotes,
listas, enfase, codigo inline, strikethrough, autolinks, HTML, pipe, barra
invertida, quebras de linha, entidades HTML, Unicode e numeros formatados.

Foram adicionados testes de integracao dos renderizadores reais para confirmar:

- estrutura Markdown interna preservada;
- valores maliciosos exibidos como literais;
- URLs, `www.` e e-mails sem tokens continuos de autolink no Markdown-fonte;
- tabelas sem colunas extras;
- Ledger protegido quando carrega nomes fornecidos pelo usuario;
- ausencia de escape duplo no fluxo real.

## Limitacoes

A protecao cobre os renderizadores Markdown existentes. Novos campos de usuario
que entrarem em relatorios futuros devem usar a mesma politica central e receber
teste de regressao.

APPSEC-004, referente a tratamento de detalhes de excecao, permanece pendente.
Auditoria de dependencias e outras melhorias defensivas tambem seguem para
fases futuras.
