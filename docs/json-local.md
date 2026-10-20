# JSON local do projeto

O JSON local salva e carrega os dados persistíveis do MVP Streamlit sem banco
de dados. A versão pública atual é `1.4`.

## Compatibilidade

O importador reconhece:

- `1.0`;
- `1.1`;
- `1.2`;
- `1.3`;
- `1.4`.

A migração é dirigida:

```text
1.0 -> 1.1 -> 1.2 -> 1.3 -> 1.4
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
- `schemas/eletrocopilot-project-1.4.schema.json`.

Os contratos `1.0`, `1.1`, `1.2` e `1.3` são históricos e congelados.
O contrato `1.4` é o corrente.

JSON local não substitui banco de dados, backup externo nem validação
profissional do projeto elétrico.
