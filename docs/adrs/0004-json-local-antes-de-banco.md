# ADR 0004 - Usar JSON local antes de banco de dados

Status: Aceita

Data: 2026-07-12

## Contexto

O MVP precisava salvar e carregar dados de entrada da interface local sem
introduzir persistencia permanente, migracoes, usuarios, seguranca de banco ou
infraestrutura de deploy.

## Decisao

Usar JSON local versionado antes de implementar banco de dados.

## Consequencias positivas

- Atende continuidade de uso local e demonstracoes academicas.
- Mantem baixa complexidade operacional.
- Facilita leitura humana e revisao por diff.
- Permite evoluir schema por meio de `schema_version`.

## Consequencias negativas e limites

- JSON local nao e banco de dados.
- Nao resolve concorrencia, historico, permissoes ou backup remoto.
- O usuario ainda precisa cuidar do arquivo salvo.

## Observacoes

O JSON salva apenas dados de entrada. Ele nao salva resultados calculados,
memorial renderizado, relatorio, PDF, norma, tabela normativa, senha, token,
cache ou dados sensiveis. Banco de dados pode ser estudado em fase futura.
