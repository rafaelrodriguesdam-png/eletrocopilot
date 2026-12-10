# JSON local do projeto

O JSON local salva e carrega os dados persistíveis do MVP Streamlit sem banco
de dados. A versão pública atual é `1.7`.

## Compatibilidade

O importador reconhece:

- `1.0`;
- `1.1`;
- `1.2`;
- `1.3`;
- `1.4`;
- `1.5`;
- `1.6`;
- `1.7`.

A migração é dirigida:

```text
1.0 -> 1.1 -> 1.2 -> 1.3 -> 1.4 -> 1.5 -> 1.6 -> 1.7
```

Cada arquivo é validado primeiro pelo contrato da versão que declarou.
Somente depois são executadas as migrações registradas.

As migrações históricas não inventam dados:

- `1.0 -> 1.1` não inventa sistema de alimentação;
- `1.1 -> 1.2` não inventa plano de ligações;
- `1.2 -> 1.3` mantém os dados de entrada e apenas amplia as classificações
  de ambiente disponíveis.

A migração `1.3 -> 1.4` adiciona totais de pontos e justificativas como nulos;
não inventa pontos físicos nem converte cargas legadas.

Não existe downgrade automático.

## Evolução dos dados persistidos

### 1.0

Persiste os dados básicos de entrada do projeto.

### 1.1

Adicionou `project.sistema_alimentacao` como campo opcional.

### 1.2

Adiciona o campo opcional de raiz:

`plano_ligacoes_circuitos`

Quando presente, ele persiste somente o contrato estrutural do plano:

- assinatura da identidade da divisão;
- assinatura da topologia da alimentação;
- identificadores de circuito;
- fases utilizadas;
- uso de neutro.

Quando não existe plano, o campo é omitido. `null` explícito é rejeitado.

Persistir um plano não significa declará-lo atualizado. Após gerar novamente
os resultados, o mecanismo normal de frescor compara suas assinaturas e
associações com a divisão e a alimentação atuais.

### 1.3

Adiciona `cozinha_area_servico` e `analogo_cozinha_servico`. A classificação
de um local como análogo é manual; o sistema não decide essa equivalência.
As versões 1.0, 1.1 e 1.2 permanecem históricas e congeladas.

### 1.4

Adiciona o total previsto de pontos TUG e a justificativa de analogia por
ambiente. Consulte [o contrato 1.4](json-schema-projeto-1.4.md) para os bloqueios
de cálculo, preservação do legado e distinção entre quantidade estimada e declarada.

### 1.5

Em **Circuitos e fases → Comprimentos dos circuitos**, informe o percurso de ida
do quadro até o ponto mais distante do circuito. O valor é opcional, positivo,
em metros, e aceita vírgula ou ponto decimal. A partir do JSON 1.5,
`comprimentos_circuitos` guarda as declarações e a assinatura da composição de
cada circuito. Projetos antigos abrem com os comprimentos em branco.

Quando a composição de um circuito muda, o valor anterior fica disponível
para revisão até que o usuário informe o comprimento revisado ou o remova.
Os comprimentos são dados de entrada para uma etapa futura de queda de tensão.

Em **Circuitos e fases → Preparação para queda de tensão**, a tabela mostra os
percursos atuais, a tensão e a corrente disponíveis pelo plano manual e a próxima
ação por circuito. Percursos com composição alterada ficam marcados para revisão,
sem reaproveitar seu valor. Planos ausentes, desatualizados ou sem resultado válido
mantêm a tensão e a corrente em branco. Circuitos sem ligação em um plano parcial
também permanecem pendentes. Esses indicadores são derivados e não entram no JSON.
O cálculo de queda de tensão depende de uma etapa futura com modelo, parâmetros
elétricos dos condutores e limite aplicável definidos.


### 1.6

Adiciona `parametros_queda_tensao`, uma coleção opcional de até 503 conjuntos de
parâmetros, com no máximo um por circuito. Cada conjunto guarda a assinatura de
composição revisada, os parâmetros elétricos e a identificação do cabo, suas
condições e fonte, o fator de deslocamento, a hipótese do modelo e um critério
opcional para o trecho. O contrato público está em
[JSON Schema 1.6](json-schema-projeto-1.6.md).

O comprimento continua exclusivamente em `comprimentos_circuitos`. Os parâmetros
podem ser salvos antes de declarar o comprimento. A ausência da coleção significa
que nada foi declarado, sem criar resistência, reatância, seção, fator ou limite
padrão. Migrações 1.0 a 1.5 preservam os dados existentes e não preenchem parâmetros.
O contrato histórico 1.5 permanece inalterado.

A exportação verifica o limite de 1 MiB em bytes UTF-8 para evitar oferecer um
arquivo que não poderia ser reimportado. Excesso gera erro, sem truncar dados.

Somente entradas são persistidas, em decimais de texto fixo. Correntes calculadas,
quedas, estados de comparação, Ledger e identidades de resultados não entram no
JSON. Importar ou exportar o arquivo não executa o cálculo de queda de tensão.
Conjuntos com assinatura antiga ou circuito removido são preservados para futura
revisão, sem reaplicação automática a outro circuito.

A sessão, o download normal e o backup de substituição preservam esses campos.
Cancelar a importação mantém os parâmetros atuais. Confirmar a substituição por
um projeto sem parâmetros limpa os antigos, assim como carregar um exemplo sem
esses dados. A integração ao formulário e à avaliação na beta fica para a etapa
seguinte.

### 1.7

Acrescenta a coleção opcional de raiz `quedas_montante`, com declarações externas
em volts, contexto revisado, fonte, revisão, data e justificativa. A ausência
continua distinta de zero. A importação não confirma o contexto automaticamente.
A coleção participa da assinatura de atualidade da interface. Não altera
resultados elétricos, CSVs ou relatórios. A candidata local da Subfase 3
acrescenta o editor de declarações; a validação AppTest e remota ainda está
pendente. Consulte o [JSON Schema 1.7](json-schema-projeto-1.7.md).

## O que não é persistido

O arquivo não contém:

- resultados calculados;
- memorial renderizado;
- relatório;
- gráficos;
- cache;
- PDFs;
- conteúdo licenciado de normas;
- senhas;
- tokens;
- chaves.

## Pipeline de importação

1. validar o limite de 1 MiB antes de ler e decodificar o arquivo;
2. interpretar tokens decimais JSON diretamente como `Decimal` e rejeitar
   chaves repetidas em qualquer objeto;
3. validar a profundidade e detectar a versão declarada;
4. validar o contrato da versão de origem;
5. executar somente migrações registradas;
6. validar novamente como versão atual;
7. reconstruir os objetos internos;
8. preparar projeto e plano para atualização conjunta da sessão;
9. somente então atualizar o `session_state`.

Valores decimais exportados continuam serializados como texto fixo. A
importação também preserva o valor literal dos números JSON quando um arquivo
válido fornece uma grandeza como token numérico. Chaves duplicadas são
rejeitadas para evitar interpretação ambígua do mesmo campo.

A importação permanece tudo-ou-nada.

## Schemas públicos

- `schemas/eletrocopilot-project-1.0.schema.json`;
- `schemas/eletrocopilot-project-1.1.schema.json`;
- `schemas/eletrocopilot-project-1.2.schema.json`;
- `schemas/eletrocopilot-project-1.3.schema.json`;
- `schemas/eletrocopilot-project-1.4.schema.json`;
- `schemas/eletrocopilot-project-1.5.schema.json`;
- `schemas/eletrocopilot-project-1.6.schema.json`;
- `schemas/eletrocopilot-project-1.7.schema.json`.

Os contratos `1.0` a `1.6` são históricos.
O contrato `1.7` é o corrente.

JSON local não substitui banco de dados, backup externo nem validação
profissional do projeto elétrico.


## Confirmação de substituição (EC-08)

Em Visão geral e Projeto, `Carregar JSON importado` valida primeiro o arquivo.
Em uma sessão inicial sem trabalho, o carregamento continua direto. Quando há
ambientes, alimentação, plano, resultados ou dados gerais/critérios diferentes
dos padrões, é preciso clicar em `Confirmar substituição`.

Antes de confirmar, é possível `Baixar backup do projeto atual` ou
`Cancelar importação`. Aguardar, cancelar ou baixar o backup preserva os dados
atuais. O backup usa o exportador existente: contém entradas e o plano manual
suportado, sem resultados calculados nem edições ainda não salvas. Se os dados
não forem exportáveis, o aplicativo informa a indisponibilidade; a pessoa pode
cancelar ou confirmar sem backup.

Trocar/remover o arquivo ou alterar o projeto/plano invalida a confirmação
apresentada. Solicite o carregamento novamente para revisar o estado atual.
Uma edição de ambiente ou carga em andamento precisa ser salva ou cancelada
pelos controles existentes antes da substituição. A confirmação agenda uma
única carga e limpa resultados derivados; gere-os novamente para revisar o
projeto importado. O limite permanece 1 MiB.
