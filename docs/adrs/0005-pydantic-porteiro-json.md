# ADR 0005 - Usar Pydantic como porteiro do JSON

Status: Aceita

Data: 2026-07-12

## Contexto

Arquivos externos carregados pelo usuario nao devem ser tratados como confiaveis.
Um JSON invalido poderia conter schema incorreto, campos extras, tipos errados
ou valores fisicos invalidos.

## Decisao

Usar modelos Pydantic v2 apenas na borda do JSON local, antes da conversao para
os modelos internos da interface Streamlit.

## Consequencias positivas

- Rejeita estrutura invalida antes de atualizar o `session_state`.
- Produz erros estruturados e mensagens amigaveis.
- Mantem importacao tudo-ou-nada.
- Evita que campos fora do contrato parecam aceitos.

## Consequencias negativas e limites

- Existe uma camada adicional de modelos para manter.
- Pydantic nao substitui DTOs internos.
- Pydantic nao calcula e nao valida regras normativas de engenharia.

## Observacoes

O Pydantic fica restrito a `presentation/streamlit/json_local.py`. Ele nao entra
no dominio, no motor de engenharia ou nos calculos eletricos.
