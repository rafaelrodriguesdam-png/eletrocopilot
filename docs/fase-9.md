# Fase 9 - Testes de Integracao e Seguranca Basica

## Objetivo

Validar o fluxo completo ja existente do EletroCopilot e registrar controles
basicos de seguranca, sem implementar novas regras de engenharia.

Esta fase nao implementa disjuntores, queda de tensao, DR, DPS, eletrodutos,
PDF, IA, banco de dados, Streamlit ou interface.

## Fluxo validado

Foi criado um teste de integracao que cobre:

- criacao de projeto residencial por DTO e caso de uso;
- cadastro de ambientes;
- cadastro de cargas especificas;
- previsao de iluminacao;
- previsao de TUG;
- agregacao de TUE/equipamentos especificos;
- divisao logica de circuitos;
- calculo de corrente aparente;
- preparacao de criterios de condutores;
- tentativa de dimensionamento preliminar com politica padrao bloqueada.

O teste confirma que o sistema atual consegue atravessar as fases ja
implementadas sem recorrer a IA, banco, interface ou PDF.

## Robustez e seguranca basica

Foram adicionados testes para entradas invalidas:

- area invalida rejeitada no DTO;
- potencia invalida rejeitada no DTO;
- tensao ausente bloqueando calculo de corrente;
- carga sem classificacao segura bloqueando divisao de circuitos;
- politica de condutor com parametros sem metadados rejeitada;
- politica demonstrativa impedida de rodar como profissional.

## Rastreabilidade

Os testes verificam que os resultados intermediarios possuem ledger quando
aplicavel. Isso preserva a premissa de que resultados de engenharia devem ser
explicaveis e auditaveis.

## Decisoes

- Testes de integracao foram colocados em `tests/integration/`.
- Dados demonstrativos de condutor permanecem restritos a testes.
- A politica padrao de condutores continua bloqueada.
- Nenhuma tabela normativa foi adicionada.
- Nenhuma nova regra de engenharia foi implementada.

## Limitacoes

- A suite ainda nao cobre interface, banco, PDF ou IA porque esses componentes
  ainda nao fazem parte do MVP implementado.
- Auditoria automatica de dependencias fica para fase futura.
- Testes de seguranca web, como XSS e CSRF, ficam para quando houver interface.
- Testes de SQL Injection ficam para quando houver persistencia.
- Testes de prompt injection ficam para quando houver adaptador de IA.

## Resultado esperado

A Fase 9 deve aumentar confianca no fluxo existente antes de qualquer avanco
para protecao, queda de tensao ou novos modulos. Ela nao autoriza iniciar
disjuntores sem aprovacao explicita.
