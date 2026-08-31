# ADRs - Decisoes arquiteturais

Architecture Decision Records registram decisoes importantes do EletroCopilot.
Cada ADR documenta contexto, decisao, motivos, consequencias e limites.

## Registros

- [ADR 0001 - Usar Streamlit como interface local do MVP](0001-streamlit-interface-local.md)
- [ADR 0002 - Manter motor de engenharia deterministico](0002-motor-engenharia-deterministico.md)
- [ADR 0003 - Bloquear condutores sem dados oficiais/licenciados](0003-bloquear-condutores-sem-dados-oficiais.md)
- [ADR 0004 - Usar JSON local antes de banco de dados](0004-json-local-antes-de-banco.md)
- [ADR 0005 - Usar Pydantic como porteiro do JSON](0005-pydantic-porteiro-json.md)
- [ADR 0006 - Adotar GitHub Actions minimo](0006-github-actions-minimo.md)
- [ADR 0007 - Nao afirmar conformidade completa com a NBR 5410](0007-nao-conformidade-completa-nbr5410.md)
- [ADR 0008 - Política de precisão, unidades e arredondamento](0008-politica-precisao-unidades-arredondamento.md)
- [ADR 0009 - Política de versionamento, proveniência e reprodutibilidade](0009-politica-versionamento-proveniencia-reprodutibilidade.md)
- [ADR 0010 - Manter Streamlit multipagina como frontend atual](0010-manter-streamlit-multipagina.md)

## Leitura recomendada

Os ADRs devem ser consultados antes de propor mudancas que afetem arquitetura,
interface, persistencia, calculos, dados normativos, CI ou estrategia de
conformidade.
