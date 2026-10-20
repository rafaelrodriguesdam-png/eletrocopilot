# JSON Schema público do projeto 1.3

O contrato `1.3` adiciona os tipos `cozinha_area_servico` e
`analogo_cozinha_servico` ao campo `project.ambientes[].tipo`. A classificação
de um ambiente como análogo é responsabilidade manual do usuário; o sistema
não deduz analogia pelo nome.

A migração dirigida é:

```text
1.0 -> 1.1 -> 1.2 -> 1.3
```

A migração `1.2 -> 1.3` não altera dados de entrada já existentes. Os schemas
1.0, 1.1 e 1.2 permanecem congelados; os novos tipos só são válidos no
contrato 1.3.

As duas categorias entram no grupo funcional de cozinha e serviço das
políticas atuais. A previsão do projeto aplica o critério alternativo de
potência quando o conjunto dos ambientes abrangidos supera seis pontos. O
modelo ainda não representa as duas tomadas de corrente sobre a bancada da pia:
a norma permite que estejam no mesmo ponto ou em pontos distintos, e o projeto
não registra pontos nem geometria física. A conferência segue com o projetista.
O projeto continua sem declarar conformidade integral com a NBR 5410.

Este contrato é histórico. A versão corrente é [1.4](json-schema-projeto-1.4.md),
que persiste totais explícitos de pontos e justificativa de analogia.
