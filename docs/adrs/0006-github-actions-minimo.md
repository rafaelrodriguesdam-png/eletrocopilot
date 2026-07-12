# ADR 0006 - Adotar GitHub Actions minimo

Status: Aceita

Data: 2026-07-12

## Contexto

O projeto passou a ter colaboracao futura prevista em GitHub privado. Era
necessario automatizar os mesmos checks ja usados localmente para reduzir risco
de regressao.

## Decisao

Adotar um workflow minimo de GitHub Actions que roda Black, Ruff, MyPy, Pytest e
MkDocs em `push` e `pull_request` para `main`.

## Consequencias positivas

- Padroniza a validacao antes de integrar mudancas.
- Aumenta confianca em Pull Requests futuros.
- Reforca que documentacao tambem precisa compilar.
- Mantem CI simples e facil de entender.

## Consequencias negativas e limites

- Nao substitui revisao tecnica humana.
- Nao executa QA visual da interface.
- Nao faz deploy, publicacao de site, release ou artefatos.

## Observacoes

A execucao local antes de commit continua recomendada. GitHub Actions valida a
qualidade automatica, mas nao torna a interface acessivel online.
