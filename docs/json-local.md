# JSON local do projeto

O JSON local salva e carrega os dados de entrada do MVP Streamlit sem banco de
dados. A versão pública atual é `1.1`.

## Compatibilidade

O importador reconhece `1.0` e `1.1`. Arquivos `1.0` são validados primeiro pelo
contrato histórico e só então passam pela migração dirigida `1.0 → 1.1`.
A migração altera apenas `schema_version`: não infere fases, neutro, tensões ou
origem dos dados. Não existe migração automática `1.1 → 1.0`.

## Dados persistidos em 1.1

Além dos campos já existentes em `1.0`, `project.sistema_alimentacao` pode salvar
fases disponíveis, neutro, tensão fase-neutro, tensão fase-fase e origem dos
dados. O campo é omitido quando o sistema de alimentação não foi declarado.

Resultados, memoriais, relatórios, fingerprints, rulesets, cache, PDFs, conteúdo
licenciado de normas, senhas, tokens e chaves não fazem parte do arquivo.

## Pipeline de importação

1. aplicar limites de tamanho e profundidade;
2. detectar a versão declarada;
3. validar o contrato Pydantic da versão de origem;
4. executar somente migrações dirigidas registradas;
5. validar novamente como versão atual;
6. converter e validar os objetos internos;
7. somente então permitir atualização do `session_state`.

Essa ordem impede que um arquivo se declare `1.0` usando campos que só nasceram
em `1.1`.

## Schemas públicos

```text
schemas/eletrocopilot-project-1.0.schema.json
schemas/eletrocopilot-project-1.1.schema.json
```

O `1.0` é histórico e congelado. O `1.1` é o contrato corrente. JSON Schema
descreve a estrutura pública; limites computacionais completos, agregados e
certas coerências cruzadas continuam no runtime.

A importação permanece tudo-ou-nada. JSON local não substitui banco de dados,
backup externo nem validação profissional do projeto elétrico.
