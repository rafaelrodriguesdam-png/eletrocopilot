# Seguranca

## Principio central

A IA nunca deve executar calculos de engenharia no EletroCopilot. Qualquer
interpretacao por linguagem natural deve terminar em dados estruturados, e todo
calculo deve ser executado por algoritmos deterministicos em Python.

Fluxo esperado:

1. usuario fornece dados;
2. interface ou adaptador organiza a entrada;
3. DTO valida a borda;
4. dominio converte grandezas para Value Objects;
5. motor deterministico calcula;
6. Calculation Ledger registra entradas, regras, formulas e resultados;
7. IA pode explicar resultados ja calculados, sem decidir engenharia.

## Validacao em camadas

O projeto usa validacao em camadas:

- DTOs com Pydantic validam entradas externas e formatos simples;
- entidades de dominio validam invariantes estruturais;
- Value Objects representam grandezas fisicas e rejeitam valores invalidos;
- motor de engenharia rejeita entradas fora de contrato;
- politicas normativas bloqueiam uso quando dados oficiais estao ausentes;
- testes cobrem casos comuns, extremos e invalidos.

## DTOs na borda

DTOs pertencem a borda da aplicacao. Eles recebem tipos simples, como texto,
numero e enum, e impedem que entradas obviamente invalidas avancem para o
dominio.

Eles nao devem conter regra normativa nem calculo de engenharia.

## Value Objects no dominio

Grandezas fisicas como area, perimetro, potencia, tensao, corrente e bitola
sao representadas por Value Objects. Isso reduz risco de misturar unidades,
aceitar valores negativos ou propagar numeros crus pelo motor.

## Calculation Ledger

O ledger e a fonte de rastreabilidade dos calculos. Cada etapa relevante deve
registrar:

- entradas;
- formula;
- regra ou referencia interna;
- resultado;
- justificativa tecnica;
- limitacoes quando aplicaveis.

Esse registro ajuda auditoria, revisao tecnica e futura geracao de memoriais.

## Politicas bloqueadas

A politica padrao de condutores permanece bloqueada sem dados
oficiais/licenciados parametrizados e auditados. Dados demonstrativos sao
permitidos apenas em testes e exigem flag explicita.

O sistema nao deve afirmar conformidade completa com a NBR 5410.

## Normas privadas

Normas privadas/licenciadas nao devem ser versionadas. O repositorio deve
ignorar pastas locais como:

- `normas_privadas/`;
- `normas_licenciadas/`;
- `private_norms/`.

O codigo pode registrar metadados e referencias compactas, mas nao deve copiar
tabelas completas ou texto extenso da norma.

## Riscos futuros

### SQL Injection

Quando banco de dados for introduzido, toda consulta deve usar ORM ou queries
parametrizadas. Entradas externas nao devem ser concatenadas em SQL.

### XSS

Quando interface web for introduzida, textos fornecidos pelo usuario devem ser
tratados como dados nao confiaveis. Renderizacao de HTML arbitrario deve ser
evitada ou sanitizada.

### Prompt Injection

Quando IA for integrada, respostas e instrucoes vindas do usuario, documentos
ou plantas devem ser tratadas como dados nao confiaveis. A IA nao deve alterar
politicas normativas, executar calculos, desativar validacoes ou escolher
decisoes de engenharia.

## Auditoria de dependencias

Plano futuro:

- manter dependencias travadas em lockfile;
- rodar auditoria de vulnerabilidades no pipeline;
- revisar licencas de dependencias;
- separar dependencias de desenvolvimento e producao;
- monitorar avisos de seguranca de bibliotecas usadas pelo projeto.

## Escopo atual

No estado atual, ainda nao existem banco, login, interface web produtiva, PDF
final, IA integrada ou persistencia. Os principais controles sao validacao de
entrada, imutabilidade dos Value Objects, politicas bloqueadas e testes.
