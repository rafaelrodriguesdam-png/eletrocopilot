# Resultados desatualizados

## Problema

A interface permite editar projeto, tensao, criterios de condutores, ambientes e
cargas depois que os resultados foram gerados. Antes desta fase, uma mudanca de
entrada poderia deixar tabelas, graficos, CSV, memorial, materiais e relatorio
parecendo atuais, mesmo quando pertenciam a uma entrada anterior.

## Decisao

O Streamlit salva uma assinatura deterministica dos dados de entrada no momento
em que o usuario clica em `Gerar resultados do projeto`. Em cada rerun, a
interface monta uma nova assinatura da entrada atual e compara com a assinatura
salva.

## Estados

- `Nao gerados`: nao existe resultado salvo ou nao existe assinatura gerada.
- `Atualizados`: resultado salvo e assinatura atual sao iguais.
- `Desatualizados`: resultado salvo existe, mas a assinatura atual mudou.

## Comportamento esperado

Quando os resultados ficam desatualizados, a interface deve:

- mostrar aviso claro;
- orientar o usuario a gerar os resultados novamente;
- ocultar graficos, CSV, memorial, materiais e relatorio antigos;
- manter JSON disponivel, pois JSON exporta apenas dados de entrada atuais.

Quando JSON valido ou exemplo residencial substituem os dados atuais, a
interface deve limpar resultado e assinatura. Quando JSON invalido falha, nada
deve ser alterado.

## O que nao entra na assinatura

- Resultado calculado.
- Markdown renderizado.
- CSV.
- Graficos.
- Mensagens temporarias.
- Estado de edicao ou cancelamento.
- Upload de arquivo.
- Data/hora de geracao.

A ordem atual de ambientes e cargas faz parte da assinatura. Portanto, uma
mudanca de ordem deve ser tratada como mudanca de entrada enquanto nao houver
uma decisao arquitetural diferente.

## Cuidados futuros

Novos campos de entrada devem entrar na assinatura antes de serem usados por
qualquer resultado. Novas saidas derivadas devem respeitar o estado
`Desatualizados` e nao podem ser exibidas como atuais quando a entrada mudou.

Todo novo campo de entrada que afete resultados deve integrar a assinatura
deterministica e possuir teste de invalidacao.

Este mecanismo nao substitui validacao tecnica. Ele apenas protege a interface
contra apresentacao acidental de saidas antigas.
