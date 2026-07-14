# Fase 22B.2 - Limites de seguranca da importacao JSON

## Objetivo

A Fase 22B.2 corrige o risco potencial APPSEC-002 identificado na auditoria
AppSec somente leitura: a importacao JSON local precisava de limites operacionais
explicitos para proteger memoria, CPU e experiencia de uso da beta privada.

Esta fase nao cria regras eletricas novas e nao altera o motor de engenharia. Os
limites sao de seguranca e robustez da interface, nao limites tecnicos de
instalacao e nao regras da ABNT NBR 5410.

## Limites adotados

Os limites ficam centralizados em
`src/eletrocopilot/presentation/streamlit/json_local.py`:

- tamanho maximo do arquivo JSON: `1_048_576` bytes, ou 1 MiB;
- ambientes importados: ate `100`;
- cargas especificas/TUE por ambiente: ate `100`;
- cargas especificas/TUE no total do arquivo: ate `500`;
- textos importados: ate `120` caracteres;
- profundidade estrutural do JSON: ate `20`.
- mensagens de validacao exibidas por tentativa: ate `20`, com uma mensagem
  resumida quando houver erros adicionais.

Esses valores sao limites operacionais da beta. Eles podem ser revistos em fase
futura conforme feedback, desempenho real e necessidade academica.

## Fluxo seguro

Na interface Streamlit, quando o objeto de upload informa tamanho, esse tamanho
e verificado antes de ler o conteudo do arquivo. Em seguida, o modulo JSON valida
o tamanho real em bytes antes de decode, `json.loads` e Pydantic.

Depois do parse, a profundidade e calculada sobre o objeto Python desserializado.
Caracteres como colchetes, chaves e aspas dentro de strings nao aumentam a
profundidade. A regra de profundidade e estrutural, nao textual.

O parser padrao tambem pode rejeitar valores numericos excessivamente grandes
antes do contrato Pydantic. Nesses casos, o `ValueError` produzido por
`json.loads` vira erro controlado, sem expor mensagem interna do Python,
traceback, caminho local ou payload.

A importacao continua atomica:

- JSON valido atualiza os dados de entrada;
- JSON invalido ou acima dos limites nao altera o estado atual;
- resultados, assinatura e dados existentes permanecem preservados em caso de
  rejeicao;
- nenhuma mensagem exibe traceback, caminho local ou payload bruto.

## Mensagens controladas

A fase adiciona mensagens amigaveis para:

- arquivo acima de 1 MiB;
- muitos ambientes;
- muitas cargas por ambiente;
- muitas cargas no total;
- texto acima de 120 caracteres;
- profundidade acima de 20;
- recursao excessiva;
- JSON malformado;
- UTF-8 invalido;
- campos extras ou valores invalidos.

Quando o arquivo contem muitos erros de validacao, apenas os primeiros 20 sao
exibidos e uma mensagem resumida informa que existem outros erros a corrigir.
Isso evita centenas de avisos na interface e preserva as mensagens amigaveis dos
primeiros itens.

## Consistencia da interface

Os campos visuais da interface aplicam o mesmo limite operacional de texto do
contrato JSON:

- Nome do projeto;
- Nome do ambiente;
- Nome da carga.

O limite visual usa a constante central `MAX_JSON_TEXT_LENGTH`, sem repetir o
valor numerico na camada Streamlit.

## Compatibilidade

O `schema_version` continua sendo `1.0`. O JSON exportado pelo proprio
EletroCopilot continua importavel. A fase nao salva resultados calculados,
memorial renderizado, lista de materiais renderizada, relatorio consolidado,
PDF, norma, tabela normativa, cache, senha, token ou dado sensivel.

## Testes

Foram adicionados testes para bordas exatas e limite + 1:

- 1 MiB aceito pelo validador de tamanho;
- 1 MiB + 1 byte rejeitado antes de `json.loads`;
- 100 ambientes aceitos e 101 rejeitados;
- 100 cargas por ambiente aceitas e 101 rejeitadas;
- 500 cargas totais aceitas e 501 rejeitadas;
- texto de 120 caracteres aceito e 121 rejeitado;
- limite de 120 caracteres aplicado a projeto, ambiente e carga;
- profundidade 20 aceita e 21 rejeitada;
- strings com chaves/colchetes nao afetam profundidade;
- `RecursionError`, `ValueError` do parser, JSON malformado e UTF-8 invalido
  viram erro controlado;
- erros Pydantic acima do limite exibem uma issue resumida;
- importacao invalida preserva o estado da interface;
- rejeicao por arquivo grande preserva projeto, resultados, assinatura e estado
  atualizado;
- importacao valida continua funcionando.

## Escopo nao alterado

Esta fase nao implementa nem altera:

- CSV;
- Markdown;
- PDF;
- IA;
- banco de dados;
- login;
- deploy;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- planta eletrica ou diagrama unifilar;
- selecao final de cabos;
- regras normativas ou calculos eletricos.

APPSEC-003 e APPSEC-004 permanecem pendentes para fases futuras separadas.
