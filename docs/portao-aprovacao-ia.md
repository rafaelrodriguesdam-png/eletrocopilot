# Portao de aprovacao para trabalho assistido por IA

## Objetivo

O portao impede que uma mudanca feita com apoio de IA seja integrada sem
evidencia tecnica e revisao humana.

## Checklist obrigatorio

1. Especificacao aprovada.
2. Branch correta.
3. Diff real revisado.
4. Requisito mapeado para teste.
5. Testes focados executados.
6. Suite completa executada.
7. Black, Ruff e MyPy executados.
8. MkDocs strict executado.
9. QA manual quando aplicavel.
10. Seguranca revisada quando aplicavel.
11. Resumo baseado no diff real.
12. Autorizacao humana antes de commit.
13. GitHub Actions verde apos integracao.
14. Validacao pos-deploy quando houver deploy.

## Leituras corretas dos sinais

- Testes passando nao provam ausencia de bugs.
- Cobertura nao equivale a seguranca.
- Snapshot nao substitui revisao semantica.
- Resumo do agente nao substitui diff.
- Toda alegacao precisa de evidencia.
- O agente nao aprova sozinho o proprio trabalho.

## Resultado esperado

Ao final do portao, a pessoa revisora decide se a fase esta aprovada,
necessita microcorrecao, esta bloqueada ou precisa de informacao adicional.
