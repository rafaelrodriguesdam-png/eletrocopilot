# ADR 0003 - Bloquear condutores sem dados oficiais/licenciados

Status: Aceita

Data: 2026-07-12

## Contexto

O dimensionamento final de condutores depende de tabelas, fatores e criterios
normativos que devem vir de fonte oficial/licenciada e parametrizacao auditavel.
Copiar tabelas protegidas para o repositorio criaria risco legal e tecnico.

## Decisao

Manter a politica padrao de condutores bloqueada enquanto nao houver dados
oficiais/licenciados parametrizados e validados em fase propria.

## Consequencias positivas

- Evita falsa conformidade com a NBR 5410.
- Protege o repositorio contra copia indevida de material normativo.
- Torna explicito que cabos finais ainda dependem de etapa futura.
- Mantem resultados honestos e rastreaveis.

## Consequencias negativas e limites

- O MVP nao seleciona bitola final de cabo.
- A lista de materiais permanece preliminar.
- Projetos gerados exigem verificacao profissional externa.

## Observacoes

Dados demonstrativos podem existir apenas em testes e sempre marcados como nao
profissionais. Eles nao devem parecer dados reais da norma.
