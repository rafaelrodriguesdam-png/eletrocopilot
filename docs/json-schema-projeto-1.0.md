# JSON Schema público do projeto 1.0

O contrato público do arquivo local do EletroCopilot está em:

```text
schemas/eletrocopilot-project-1.0.schema.json
```

Ele usa o JSON Schema Draft 2020-12 e possui o identificador:

```text
urn:eletrocopilot:schema:project:1.0
```

## Escopo

O schema descreve os dados de entrada salvos pelo MVP:

- versão do arquivo;
- nome e tensão padrão do projeto;
- critérios de condutor mantidos para rastreabilidade;
- ambientes;
- cargas declaradas.

Resultados calculados, relatórios renderizados, PDFs, fingerprints, rulesets,
credenciais e estado interno do Streamlit não fazem parte do arquivo 1.0.

## Versão e compatibilidade

A única versão pública suportada atualmente é `1.0`. Versões ausentes,
desconhecidas, antigas não suportadas ou futuras são rejeitadas. O registro de
migrações de produção permanece vazio até existir uma versão real que exija uma
migração direcionada e testada.

## Números decimais

O exportador grava valores `Decimal` como strings canônicas em notação fixa. O
importador também aceita números JSON e strings numéricas seguras em notação
fixa ou científica.

O schema representa essas formas públicas, mas o Pydantic continua sendo o
contrato executável responsável pelos limites computacionais de precisão,
expoente e magnitude.

## Validações que permanecem no runtime

Algumas regras não são expressas integralmente pelo JSON Schema:

- limite do arquivo de 1 MiB;
- profundidade máxima da estrutura;
- limite agregado de 500 cargas entre todos os ambientes;
- limites computacionais completos de `Decimal`;
- faixa de temperatura quando recebida como string numérica;
- validação final dos objetos internos do projeto.

Por isso, um arquivo aprovado pelo schema ainda deve passar pelo importador
oficial do EletroCopilot antes de atualizar a interface.

## Exemplos verificáveis

A pasta `schemas/examples` contém:

- um projeto 1.0 válido;
- um arquivo inválido com versão desconhecida;
- um arquivo inválido com campo fora do contrato.

Os testes automatizados verificam as duas direções principais:

1. arquivos exportados pelo EletroCopilot devem validar no schema público;
2. o exemplo público válido deve ser importável pelo contrato Pydantic real.

Os exemplos inválidos devem ser rejeitados tanto pelo schema quanto pelo
importador.
