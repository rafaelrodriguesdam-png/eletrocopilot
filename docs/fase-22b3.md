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
URLs continuas ainda podiam aparecer como texto azul, sublinhado e
potencialmente clicavel por reconhecimento automatico do renderer Markdown do
Streamlit.

A politica central foi ampliada para quebrar tokens de autolink no
Markdown-fonte usando escape explicito de pontuacao:

- `https://exemplo.invalid` vira `https\://exemplo.invalid`;
- `http://exemplo.invalid` vira `http\://exemplo.invalid`;
- `www.exemplo.invalid` vira `www\.exemplo.invalid`;
- `usuario@exemplo.invalid` vira `usuario\@exemplo.invalid`.

O objetivo e manter a aparencia renderizada equivalente, sem usar caracteres
invisiveis, sem colocar todos os valores em codigo inline e sem alterar dados no
dominio, JSON ou motor de engenharia.

APPSEC-003 somente deve ser considerado totalmente mitigado depois de nova
validacao remota confirmando ausencia de autolinks residuais nos relatorios
Markdown exibidos pela beta.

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
