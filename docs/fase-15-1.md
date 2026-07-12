# Fase 15.1 - Blindagem do JSON com Pydantic

## Objetivo

A Fase 15.1 reforca a importacao do JSON local usando Pydantic v2 como camada
de validacao na borda externa do arquivo. O objetivo e tratar o arquivo enviado
pelo usuario como dado nao confiavel antes de converter para os objetos internos
da interface Streamlit.

## Decisao arquitetural

O Pydantic fica apenas em `presentation/streamlit/json_local.py`, porque o JSON
local e contrato da interface. Ele nao entra no dominio, na aplicacao, no motor
de engenharia, nos DTOs internos ou nas regras normativas.

O fluxo permanece:

1. usuario escolhe um JSON local;
2. o conteudo bruto e lido;
3. Pydantic valida estrutura, tipos, campos obrigatorios, campos extras e
   `schema_version`;
4. se o arquivo for valido, ele e convertido para `StreamlitProjectInput`;
5. a validacao interna da interface roda novamente;
6. somente depois o `session_state` e atualizado;
7. se houver erro, a interface mostra mensagem amigavel e nao altera o estado.

## Modelos criados

- `JsonProjectFileModel`
- `JsonProjectModel`
- `JsonAmbienteModel`
- `JsonCargaModel`
- `JsonConductorCriteriaModel`

Todos usam `ConfigDict(extra="forbid")` para rejeitar campos desconhecidos.

## Validacoes cobertas

- `schema_version` obrigatorio e igual a `"1.0"`;
- nome de projeto obrigatorio;
- tensao padrao positiva;
- ambientes como lista;
- nome, tipo, area e perimetro de ambiente validos;
- cargas como lista;
- nome, tipo, potencia, quantidade e tensao opcional de carga validos;
- criterios de condutores reconhecidos;
- campos extras rejeitados em qualquer nivel do contrato;
- JSON malformado e UTF-8 invalido tratados com erro amigavel.

## Por que Pydantic nao substitui DTOs

Os DTOs continuam representando a fronteira entre interface/aplicacao e dominio.
Os modelos Pydantic desta fase representam apenas o arquivo externo de entrada.
Depois da validacao, o sistema converte para os objetos internos ja usados pela
interface e pelo caso de uso existente.

## Limites da fase

Pydantic nao executa calculo eletrico, nao interpreta a NBR 5410, nao adiciona
regra normativa e nao substitui validacao profissional. A fase tambem nao
implementa CSV, Excel, graficos, PDF, IA, banco, login, deploy, Docker,
FastAPI, disjuntores, queda de tensao, DR, DPS, eletrodutos, planta eletrica,
diagrama unifilar ou selecao final de cabos.
