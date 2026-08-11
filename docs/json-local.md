# JSON local do projeto

O JSON local salva e carrega os dados persistíveis do MVP Streamlit sem banco
de dados. A versão pública atual é `1.2`.

## Compatibilidade

O importador reconhece:

- `1.0`;
- `1.1`;
- `1.2`.

A migração é dirigida:

```text
1.0 -> 1.1 -> 1.2
```

Cada arquivo é validado primeiro pelo contrato da versão que declarou.
Somente depois são executadas as migrações registradas.

As migrações históricas não inventam dados:

- `1.0 -> 1.1` não inventa sistema de alimentação;
- `1.1 -> 1.2` não inventa plano de ligações.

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

1. validar limites de entrada;
2. detectar a versão declarada;
3. validar o contrato da versão de origem;
4. executar somente migrações registradas;
5. validar novamente como versão atual;
6. reconstruir os objetos internos;
7. preparar projeto e plano para atualização conjunta da sessão;
8. somente então atualizar o `session_state`.

A importação permanece tudo-ou-nada.

## Schemas públicos

- `schemas/eletrocopilot-project-1.0.schema.json`;
- `schemas/eletrocopilot-project-1.1.schema.json`;
- `schemas/eletrocopilot-project-1.2.schema.json`.

Os contratos `1.0` e `1.1` são históricos e congelados.
O contrato `1.2` é o corrente.

JSON local não substitui banco de dados, backup externo nem validação
profissional do projeto elétrico.
