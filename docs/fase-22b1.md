# Fase 22B.1 - Neutralizacao de formulas em CSV

## Objetivo

Corrigir exclusivamente o achado confirmado APPSEC-001 da auditoria AppSec:
CSV Formula Injection nas exportacoes CSV do EletroCopilot.

Esta fase nao altera calculos, motor de engenharia, JSON, Markdown, graficos,
interface, dependencias ou regras normativas.

## Origem

A auditoria AppSec somente leitura identificou que campos textuais exportados em
CSV podiam iniciar por caracteres interpretados como formulas por aplicativos de
planilha.

Exemplos de prefixos perigosos:

- `=`
- `+`
- `-`
- `@`
- tabulacao
- retorno de carro
- quebra de linha

Aspas produzidas pelo formato CSV nao neutralizam a interpretacao como formula
em planilhas. Tabulacao tambem nao foi adotada como neutralizacao, pois e parte
dos prefixos perigosos.

## Politica adotada

A politica escolhida para esta fase foi prefixar strings perigosas com um
apostrofo literal antes de chamar `csv.writer`.

Exemplos:

| Entrada | Saida CSV esperada |
| --- | --- |
| `=1+1` | `'=1+1` |
| `+SUM(1,1)` | `'+SUM(1,1)` |
| `-comando` | `'-comando` |
| `@valor` | `'@valor` |
| `\tvalor` | `'\tvalor` |
| `\rvalor` | `'\rvalor` |
| `\nvalor` | `'\nvalor` |
| `Sala` | `Sala` |
| string vazia | string vazia |
| `127` numerico | `127` numerico entregue ao `csv.writer` |

Texto ja iniciado por apostrofo nao recebe um segundo apostrofo.

## Aplicacao central

A neutralizacao foi aplicada em um unico ponto: `_write_csv`, no modulo
`src/eletrocopilot/presentation/streamlit/csv_export.py`.

Todos os exportadores atuais usam esse ponto central:

- quadro de cargas;
- circuitos;
- correntes;
- materiais preliminares.

Essa decisao evita duplicacao e reduz o risco de uma exportacao existente ficar
desprotegida.

## Compatibilidade

Foram preservados:

- codificacao UTF-8 com BOM;
- delimitador `;`;
- terminador de linha `\n`;
- ordem das colunas;
- cabecalhos;
- nomes dos arquivos CSV;
- MIME type;
- API publica dos exportadores;
- resultados deterministicos ja calculados.

Valores nao textuais nao sao convertidos em string pela neutralizacao. Eles
continuam sendo entregues ao `csv.writer`.

## Testes

Os testes cobrem:

- prefixos `=`, `+`, `-` e `@`;
- tabulacao, retorno de carro e quebra de linha no primeiro caractere;
- texto seguro;
- string vazia;
- inteiro;
- `Decimal`;
- texto ja iniciado por apostrofo;
- avaliacao de todas as celulas de uma linha;
- preservacao de UTF-8-SIG, delimitador e estrutura;
- exportacao publica de quadro de cargas com ambiente perigoso;
- exportacao publica de circuitos com ambiente e TUE perigosos;
- exportacao publica de materiais preliminares com descricao, ambiente, circuito
  e observacao perigosos.

## Limitacoes

Alguns aplicativos de planilha podem exibir o apostrofo literal. Essa escolha e
intencional nesta fase por ser uma estrategia simples e rastreavel de
neutralizacao. A compatibilidade fina com clientes de planilha especificos deve
ser validada por revisao humana antes de ampliar a beta.

Esta fase nao corrige:

- APPSEC-002: limites de JSON;
- APPSEC-003: interpretacao de Markdown fornecido pelo usuario;
- APPSEC-004: detalhe tecnico de excecoes inesperadas;
- auditoria de dependencias;
- configuracoes remotas do Streamlit Community Cloud.

## Resultado

APPSEC-001 foi tratado no codigo de exportacao CSV. O motor de engenharia,
calculos eletricos, JSON local, Markdown e interface visual permanecem fora do
escopo desta fase.
