# Proposal

## Problem

APPSEC-003 identificou risco potencial de interpretacao Markdown de textos
fornecidos pelo usuario nos relatorios do EletroCopilot. Nao ha XSS ou execucao
de JavaScript confirmada; o risco e a alteracao da apresentacao por links,
imagens, titulos, listas, tabelas, citacoes, HTML inline ou enfase Markdown.

A microcorrecao 22B.3a tentou tratar autolinks residuais observados na beta
remota, mas a validacao posterior mostrou que o escape com barra invertida
ainda era interpretado como link clicavel pelo Streamlit. A microcorrecao
22B.3b substitui essa estrategia por `code span` aplicado somente ao token
URL/e-mail comprovado localmente. Uma revisao humana posterior ajustou a ordem
de processamento para detectar tokens no texto normalizado original, antes do
escape Markdown dos demais segmentos.

## Motivation

A beta privada ja exibe memorial, levantamento preliminar e relatorio
consolidado em Markdown. Como nomes de projeto, ambientes e cargas podem vir da
interface ou de JSON local, esses valores devem ser exibidos como texto literal
quando aparecem em relatorios.

## Expected Result

Valores nao confiaveis devem ser protegidos na camada de renderizacao Markdown,
sem alterar dominio, DTOs, JSON, motor de engenharia ou os documentos Markdown
internos gerados pelo sistema.

## Scope

- In scope: politica central de protecao de texto fornecido pelo usuario.
- In scope: protecao de texto inline e celulas de tabela.
- In scope: memorial, levantamento preliminar e relatorio consolidado.
- In scope: testes unitarios da politica e testes de regressao dos renderizadores.
- In scope: documentacao da Fase 22B.3.
- In scope: microcorrecao 22B.3b para neutralizacao comprovada localmente de
  autolinks residuais.

## Out of Scope

- Out of scope: alteracao do relatorio de auditoria APPSEC-003.
- Out of scope: APPSEC-004 e politica de excecoes.
- Out of scope: CSV e limites de importacao JSON.
- Out of scope: dominio, DTOs, schema JSON e persistencia.
- Out of scope: Streamlit Cloud, CI, dependencias ou infraestrutura.
- Out of scope: motor de engenharia, calculos eletricos e regras normativas.

## Risks

- Risk: aplicar escape no documento inteiro destruiria a estrutura Markdown
  gerada internamente.
- Risk: esquecer campos derivados de entradas do usuario manteria lacunas.
- Risk: escapar mais de uma vez reduziria legibilidade.
- Risk: novos campos futuros podem entrar em relatorios sem passar pela politica.

## Required Approval

Aprovacao humana e necessaria antes de commit, merge ou push.
