# Fase 23F - Contrato de versionamento e reprodutibilidade

## Objetivo

Mapear o comportamento atual do EletroCopilot e formalizar o contrato futuro de
versionamento de regras, proveniência, fingerprints, JSON público, migrações e
cache. Esta fase é exclusivamente documental: nenhum hash, manifesto, schema,
migração ou cache foi implementado.

## Escopo e arquivos examinados

O levantamento abrangeu:

- `AGENTS.md`, `CLAUDE.md` e governança de agentes/revisão humana;
- arquitetura, roadmap, ADRs 0001 a 0008 e fases 23C, 23C.1, 23D e 23E;
- modelos e adaptadores JSON em `presentation/streamlit/json_local.py`;
- modelos puros, assinatura de entradas e fluxo em
  `presentation/streamlit/flow.py`;
- aplicação atômica do JSON e `session_state` em `app.py`;
- segurança numérica e Value Objects;
- iluminação, TUG, TUE, previsão, circuitos, corrente e condutores;
- políticas, referências, versão e hipóteses em `standards/nbr5410`;
- Calculation Ledger, memorial, pacote consolidado e formatadores;
- testes de JSON, frescor de resultados, Ledger e propriedades;
- OpenSpecs de JSON, segurança numérica, relatórios e contrato matemático;
- buscas de cache em código, testes, documentação e especificações.

## Mapa atual

```text
Entrada Streamlit ou JSON 1.0
  -> validação de borda e segurança numérica
  -> StreamlitProjectInput
  -> DTOs e entidades/Value Objects
  -> políticas e algoritmos determinísticos
  -> resultados + Calculation Ledgers
  -> memorial, materiais, relatório, CSV e gráficos

Entrada atual
  -> StreamlitProjectInputSignature
  -> comparação com assinatura da última geração
  -> Atualizados ou Desatualizados na sessão
```

A assinatura atual é uma estrutura imutável de controle de frescor. Ela não é
exportada, não é um digest completo, não registra a versão do motor e não está
ligada a um manifesto de regras. O único SHA-256 em produção é um marcador
defensivo limitado para Decimals inseguros nessa assinatura; ele não é um
fingerprint de cálculo.

O pacote Python declara versão `0.1.0`, mas o fluxo não registra essa versão nos
resultados ou Ledgers. A política residencial declara
`EletroCopilot NBR5410 residencial MVP v0.9`, sem hash de conteúdo.

### Estado atual e propostas futuras

O estado atual inclui `schema_version` 1.0, importação/exportação com Pydantic,
campos extras e versões desconhecidas rejeitados, serialização determinística
do exportador, referências parciais no Ledger, assinatura de frescor da
interface, ausência de cache de resultados de engenharia nos padrões
pesquisados e regras ainda parcialmente incorporadas ao código.

Permanecem propostas futuras: `RulesetManifest`, pacote imutável de regras,
`calculation_fingerprint`, `report_file_hash`, canonicalização Decimal própria
para fingerprints, JSON Schema público, migrações, preservação do arquivo
original importado e proveniência completa no Ledger. Nenhum desses mecanismos
foi implementado nesta fase.

## Inventário do JSON atual

### Contrato e fluxo

- Modelo raiz: `JsonProjectFileModel`.
- Modelos internos do arquivo: `JsonProjectModel`, `JsonAmbienteModel`,
  `JsonCargaModel` e `JsonConductorCriteriaModel`.
- Versão: constante `STREAMLIT_PROJECT_JSON_SCHEMA_VERSION = "1.0"` e campo
  `schema_version: Literal["1.0"]`.
- Exportador: `export_streamlit_project_to_json`.
- Estrutura intermediária: `build_streamlit_project_json_data`.
- Importador: `import_streamlit_project_from_json`.
- Configuração Pydantic: `extra="forbid"` e modelos congelados.
- Serialização determinística atual do exportador: UTF-8,
  `ensure_ascii=False`, indentação de dois espaços e chaves ordenadas; listas
  preservam a ordem recebida. Isso não é implementação da RFC 8785.
- Decimal exportado: string em notação fixa por
  `safe_decimal_to_fixed_string`.
- Enums: seus valores textuais `.value`.
- Versão desconhecida: rejeitada explicitamente.
- Migrações: inexistentes.
- JSON Schema versionado: inexistente.
- Arquivo bruto original: não é preservado como artefato do projeto; o payload é
  parseado, validado e reconstruído nos modelos internos.
- Aplicação: somente depois da validação completa; o projeto importado é aplicado
  no rerun seguinte, e resultados/assinatura anteriores são limpos.

### Formato produzido e formas aceitas

O formato canônico de exportação definido pelo EletroCopilot é mais restrito
que todas as formas compatíveis aceitas pelo importador:

- o exportador sempre produz Decimals como strings em notação fixa;
- o importador aceita números JSON e strings numéricas que passem pela política
  de segurança numérica;
- uma string exponencial segura, como `"1E+1"`, pode ser importada e será
  reexportada como `"10"`;
- `quantidade` aceita somente inteiro JSON; booleano e string são rejeitados;
- `tensao_v` pode ser omitida ou receber `null`;
- nomes devem conter ao menos um caractere diferente de espaço;
- `cargas` é obrigatória no documento, mas sua lista pode ser vazia;
- cada ambiente admite no máximo 100 cargas e o projeto, no máximo 500;
- após Pydantic e validação completa do fluxo, o projeto precisa ter pelo menos
  um ambiente.

As formas adicionais do importador existem para compatibilidade de entrada e
não transformam números JSON ou notação exponencial no formato canônico de
exportação. A expressão “canônico” nesta fase descreve o formato de exportação
do EletroCopilot, não a canonicalização geral da RFC 8785.

### Tabela de campos

| Campo | Origem atual | Tipo | Presença | Fingerprint futuro | Justificativa e risco |
| --- | --- | --- | --- | --- | --- |
| `schema_version` | `JsonProjectFileModel` | literal `"1.0"` | obrigatória | sim | Define interpretação; nova versão pode mudar semântica. |
| `project` | modelo raiz | objeto | obrigatório | contêiner | Não é valor isolado; seus campos técnicos participam. |
| `project.nome` | `JsonProjectModel` | texto não vazio, até 120 | obrigatório | não | Identificação humana; hoje invalida a UI, mas não muda matemática. |
| `project.tensao_padrao_v` | projeto | exporta string fixa; importa número/string positivos | obrigatório | sim | Pode definir corrente quando não há tensão mais específica. |
| `criterios_condutor` | projeto | objeto | obrigatório | contêiner | Afeta preparação e status de condutores do fluxo completo. |
| `material` | critérios | enum | obrigatório | sim | Critério técnico rastreado. |
| `tipo_isolacao` | critérios | enum | obrigatório | sim | Critério técnico rastreado. |
| `metodo_instalacao` | critérios | enum | obrigatório | sim | Critério técnico rastreado. |
| `numero_condutores_carregados` | critérios | enum | obrigatório | sim | Critério técnico rastreado. |
| `tipo_instalacao` | critérios | enum | obrigatório | sim | Critério técnico rastreado. |
| `temperatura_ambiente_c` | critérios | exporta string fixa; importa número/string entre -50 e 100 | obrigatório | sim | Política de segurança/campo; poderá afetar regra futura. |
| `ambientes` | projeto | lista, até 100; ao menos um após validação completa | obrigatória | sim | Agrupa entradas; ordem atual é preservada. |
| `ambientes[].nome` | ambiente | texto não vazio, até 120 | obrigatório | sim por enquanto | Identifica associação dos resultados; não há ID estável alternativo. |
| `ambientes[].tipo` | ambiente | enum | obrigatório | sim | Seleciona políticas de iluminação e TUG. |
| `ambientes[].area_m2` | ambiente | exporta string fixa; importa número/string positivos | obrigatório | sim | Entrada de previsão de carga. |
| `ambientes[].perimetro_m` | ambiente | exporta string fixa; importa número/string positivos | obrigatório | sim | Entrada da quantidade de TUG. |
| `ambientes[].cargas` | ambiente | lista que pode ser vazia; até 100 e total até 500 | obrigatória | sim | Cargas declaradas e sua associação ao ambiente. |
| `cargas[].nome` | carga | texto não vazio, até 120 | obrigatório | sim por enquanto | Identifica circuito/ledger; não há ID estável alternativo. |
| `cargas[].tipo` | carga | enum | obrigatório | sim | Seleciona tratamento suportado da carga. |
| `cargas[].potencia_va` | carga | exporta string fixa; importa número/string positivos | obrigatório | sim | Entrada direta de potência aparente unitária. |
| `cargas[].quantidade` | carga | inteiro JSON de 1 a 1.000.000 | obrigatório | sim | Booleano/string são rejeitados; o limite é operacional. |
| `cargas[].tensao_v` | carga | exporta string fixa/`null`; importa número/string positivos, `null` ou ausência | opcional | sim | Pode definir a tensão do circuito; ausência também é semântica. |

Os limites de bytes, profundidade, cardinalidade, texto e quantidade são
políticas operacionais de segurança, não regras elétricas ou normativas.

### Compatibilidade observada

- Campos extras são rejeitados em todos os níveis.
- Campos obrigatórios ausentes e enums desconhecidos são rejeitados.
- A única versão aceita é 1.0; não existe fallback ou migração.
- A serialização determinística atual do exportador faz round-trip completo e
  possui teste tradicional e teste baseado em propriedades.
- O contrato salva apenas entradas, sem resultados, relatórios, Ledger ou
  assinatura de frescor.
- A forma original do arquivo, ordem de chaves e espaços não são preservados.
- A escala Decimal pode ser preservada: `10`, `10.0` e `10.00` continuam
  diferentes como texto fixo. A entrada segura `"1E+1"` pode ser aceita pelo
  importador e é reexportada como `"10"`.

## Inventário de regras e políticas

| Categoria | Estado atual | Exemplos e localização |
| --- | --- | --- |
| A. Estruturais/computacionais | Parte em políticas, parte no motor | Soma TUE, agregação de previsão, agrupamento de circuitos, prioridade de tensão e `I = S / U`. |
| B. Apresentação | Adaptadores dedicados | `ROUND_HALF_UP`, casas visuais, Markdown, CSV e conversão final para `float` nos gráficos. |
| C. Segurança | Constantes e validadores de borda | `numeric_safety.py`, limites JSON, quantidade máxima e proteção de Markdown/CSV. |
| D. Normativas | Parâmetros em `standards/nbr5410/residential.py` | Políticas de iluminação e TUG com referências compactas; não representam a norma completa. |
| E. Constantes técnicas | Distribuídas conforme responsabilidade | Unidades dos Value Objects, fórmulas internas, taxonomias e parâmetros de políticas. |
| F. Proveniência | Parcial | `POLICY_VERSION`, edição da fonte, `StandardReference`, metadados de condutores e `AppliedRule`. |

### Regras parametrizadas

- `LightingMinimumPowerPolicy` centraliza parâmetros da previsão mínima de
  iluminação.
- `TugQuantityPolicy` centraliza critérios por taxonomia de ambiente.
- `TugPowerPolicy` centraliza faixas e potências de TUG.
- `ResidentialCircuitDivisionPolicy` descreve tipos e agrupamento lógico.
- `ResidentialConductorPreliminarySizingPolicy` recebe um
  `ConductorSizingParameterSet` e mantém a política padrão bloqueada.
- `ConductorSizingParameterSet` modela metadados, critérios suportados, seções,
  capacidade, mínimos, fatores e mapeamentos, mas o conjunto padrão está vazio.

### Regras incorporadas ao código

- TUE: potência unitária multiplicada pela quantidade e agregada.
- Previsão: soma das parcelas por ambiente e projeto.
- Corrente: potência aparente dividida pela tensão.
- Resolução de tensão: circuito, cargas associadas e projeto, nessa prioridade.
- Seleção preliminar de condutor: primeira seção compatível cuja capacidade
  parametrizada atende à corrente, quando uma política autorizada existe.
- Formatação visual e serialização determinística atual são funções de
  adaptadores.

O projeto possui módulos de políticas, mas ainda não possui um pacote normativo
independente, imutável e hasheável. Uma parte importante da semântica continua
nos algoritmos Python. Portanto, `POLICY_VERSION` não basta para demonstrar o
conteúdo exato usado.

## Auditoria de cache

Foram pesquisados no repositório:

- `st.cache`, `st.cache_data` e `st.cache_resource`;
- `cache_data` e `cache_resource`;
- `functools.cache` e `functools.lru_cache`;
- decorators próprios com `cache`/`lru_cache`;
- referências genéricas a `cache`;
- estado global e `session_state` reutilizado entre reruns.

Dentro do repositório e dos padrões pesquisados, não foram encontradas
ocorrências de `st.cache`, `st.cache_data`, `st.cache_resource`,
`functools.cache` ou `functools.lru_cache`, nem cache manual de resultados de
engenharia. As ocorrências textuais de “cache” no produto são avisos de que
cache não é exportado no JSON. Essa conclusão não cobre caches internos do
navegador, da plataforma ou de bibliotecas externas.

`st.session_state` mantém dados de entrada, resultado, assinatura da última
geração e estados de edição por sessão. O resultado antigo pode permanecer
internamente durante um rerun, mas só é exibido quando a assinatura corresponde
às entradas válidas atuais. Isso é estado de sessão, não cache compartilhado e
não prova reprodutibilidade.

### Princípios para cache futuro

- Cache não será fonte oficial de resultados.
- O fluxo deverá produzir o mesmo resultado com cache vazio.
- Entradas, versão do motor, ruleset e seu hash participarão da chave ou da
  invalidação.
- Mudança de regra invalidará resultados anteriores.
- Arquivos não confiáveis não serão desserializados de cache.
- Objetos mutáveis de projeto não serão compartilhados globalmente.
- `ttl` e `max_entries` serão avaliados conforme memória, privacidade e uso.

## Proposta de `RulesetManifest`

| Campo | Significado | Restrição futura |
| --- | --- | --- |
| `manifest_schema_version` | Versão da estrutura do manifesto | Obrigatória e independente da versão das regras. |
| `ruleset_id` | Identidade estável da família de regras | Não muda entre revisões da mesma família. |
| `ruleset_version` | Revisão imutável do conteúdo publicado | Conteúdo diferente exige versão diferente. |
| `source_reference` | Referência compacta permitida | Não contém texto/tabela protegida. |
| `source_revision` | Edição/revisão consultada | Não implica validação oficial. |
| `ruleset_payload_schema_version` | Versão do formato canônico do payload efetivo | Mudança estrutural exige nova versão declarada. |
| `content_hash_algorithm` | Algoritmo do digest | Exemplo conceitual: `sha256`. |
| `content_hash` | Digest hexadecimal do pacote efetivamente usado | Não é hash apenas dos metadados do manifesto. |
| `status` | Estado de governança | `draft`, `internally_reviewed`, `approved_for_use` ou `retired`. |
| `reviewed_at` | Data/hora da revisão interna | Obrigatória a partir de revisão; timezone explícito. |
| `effective_from` | Início confirmado de uso | Opcional; nunca presumido ou retroativo. |
| `notes`/`justification` | Escopo, limites e decisão | Opcional, sem conteúdo licenciado. |

`approved_for_use` expressa somente aprovação interna para um escopo declarado.
Não significa certificação, homologação externa ou implementação completa da
ABNT NBR 5410.

O `content_hash` deverá cobrir a projeção canônica de parâmetros, classificações,
mapeamentos e identificadores de fórmulas efetivamente consumidos. Metadados
mutáveis, o próprio campo de hash, PDFs e conteúdo não autorizado ficam fora.
Uma representação autodescritiva conceitual é:

```yaml
ruleset_payload_schema_version: "1"
content_hash_algorithm: sha256
content_hash: "<digest hexadecimal>"
```

O algoritmo e a versão do formato canônico são parte obrigatória da
proveniência. O digest demonstra igualdade do payload definido, mas não prova
correção, autoria ou conformidade normativa.

## Contrato das impressões digitais

### `calculation_fingerprint`

Participantes futuros:

- `fingerprint_schema_version`;
- `fingerprint_algorithm`, inicialmente `sha256` como decisão conceitual;
- `fingerprint_digest`, em representação hexadecimal;
- `project_schema_version`;
- entradas técnicas relevantes em forma canônica;
- `ruleset_id`, `ruleset_version` e `ruleset_content_hash`;
- `engine_version` e `engine_build`, quando disponível;
- parâmetros explícitos aplicados.

Exclusões:

- data/hora de geração;
- caminho local e nome do computador;
- tema, aba ou estado visual do Streamlit;
- UUIDs temporários e metadados de sessão;
- ordem sem significado técnico;
- relatório renderizado e seus bytes.

O fingerprint deverá ser calculado de um payload estruturado, com versão de
schema e canonicalização declaradas. A representação será autodescritiva por
meio de `fingerprint_algorithm: sha256` e `fingerprint_digest: <hex>`. Um
identificador curto poderá ser exibido, mas o Ledger preservará algoritmo e
digest completos. A serialização exata, os testes de estabilidade e o
tratamento operacional de colisões pertencem à Fase 23H.

### `report_file_hash`

Representará os bytes exatos de um relatório final. Mudanças de data, encoding,
quebras de linha, formatação, ordem visual ou metadados incorporados poderão
alterá-lo sem mudar o cálculo.

| Conceito | Identifica | Estável diante de formatação? | Uso |
| --- | --- | --- | --- |
| `calculation_fingerprint` | cálculo lógico e sua proveniência | sim | reprodução, comparação e invalidação |
| `report_file_hash` | arquivo exato | não | integridade e comparação do artefato |

## Canonicalização decimal futura

O comportamento atual usa `format(decimal, "f")`: remove notação científica,
mas preserva a escala de `10.0` e `10.00` e preserva sinal/escala de zero.

A forma canônica futura usada em fingerprints será:

- notação fixa;
- zeros fracionários finais removidos;
- ponto decimal somente quando houver fração significativa;
- qualquer zero representado por `0`;
- zero negativo normalizado para `0`;
- nenhuma notação científica;
- nenhum arredondamento adicional;
- valores validados antes por `numeric_safety.py`;
- escala lexical original fora da identidade matemática.

| Entrada lexical | JSON 1.0 atual | Forma canônica futura de valor |
| --- | --- | --- |
| `10` | `"10"` | `10` |
| `10.0` | `"10.0"` | `10` |
| `10.00` | `"10.00"` | `10` |
| `1E+1` | `"10"` | `10` |
| `-0.00` | `"-0.00"` quando o campo admite zero | `0` |

O texto digitado poderá ser registrado separadamente no Ledger futuro, mas não
deverá causar fingerprints diferentes para o mesmo valor matemático. A
apresentação continuará aplicando sua própria formatação. Nenhuma precisão
global nova é definida.

As representações têm responsabilidades diferentes:

| Etapa | Representação | Estado |
| --- | --- | --- |
| Valor original informado | Texto ou número JSON recebido | Atual; pode ser descartado após importação. |
| Valor Decimal validado | `Decimal` após coerção e `numeric_safety.py` | Atual. |
| Representação usada no cálculo | Valor do Value Object/DTO sem arredondamento visual novo | Atual. |
| Representação canônica para fingerprint | Notação fixa, zeros finais removidos e zero assinado normalizado | Proposta futura. |
| Valor apresentado | Texto formatado conforme o adaptador de saída | Atual, separado da identidade matemática. |

## JSON Schema e ciclo de versões futuro

1. Os modelos Pydantic continuam sendo a fonte principal do contrato
   executável.
2. O artefato público adotará o nome `project-1.0.schema.json` e representará o
   formato canônico produzido pelo exportador, não todas as formas permissivas
   de entrada.
3. O snapshot usa `$schema` e `$id` estáveis e fica versionado no repositório.
4. A geração poderá exigir personalização do JSON Schema do Pydantic;
   `JsonProjectFileModel.model_json_schema()` isoladamente não representa
   automaticamente todo o contrato executável.
5. Exemplos válidos e inválidos acompanham cada versão suportada.
6. Versões desconhecidas continuam sendo rejeitadas explicitamente.
7. Migrações existem somente entre pares/direções declarados e testados.
8. O arquivo bruto original é preservado antes de qualquer migração futura.
9. A migração produz novo documento; não sobrescreve silenciosamente o original.
10. Validação estrutural permanece separada de coerência elétrica e normativa.

Hoje há restrições em `BeforeValidator`, `AfterValidator`, `model_validator` e
no fluxo anterior ou posterior ao Pydantic. Positividade e segurança de
Decimals, temperatura entre -50 e 100, quantidade entre 1 e
`MAX_LOAD_QUANTITY`, nomes não vazios após `strip`, ao menos um ambiente,
limites de cargas por ambiente e no projeto, bytes e profundidade podem não
aparecer automaticamente no schema gerado. Restrições representáveis deverão
ser incorporadas ao schema público; limites externos continuarão documentados
como parte do contrato executável.

A Fase 23I deverá provar que todo documento exportado valida no schema, todo
documento válido no schema é aceito pelo importador, restrições representáveis
dos validadores aparecem no artefato e divergências entre schema, Pydantic e
fluxo são detectadas. Formas adicionais aceitas pelo importador terão testes
separados, e versões desconhecidas continuarão rejeitadas.

Evita-se manter manualmente dois contratos independentes. Esta fase não gera o
schema e não altera `schema_version` 1.0.

## Proveniência e Calculation Ledger

### O que já existe

- `LedgerValue`: nome, Decimal/texto, unidade e descrição.
- `Formula`: expressão, variáveis e descrição.
- `AppliedRule`: código, fonte, título, versão, edição e justificativa.
- `CalculationStep`: entradas, fórmula, regras, resultado, justificativa,
  observações, timestamp e UUID.
- `CalculationLedger`: contexto, passos e UUID.
- Conversão de `StandardReference` para `AppliedRule`.
- Política interna e edição da fonte presentes em referências aplicadas.

### O que existe parcialmente

- Fórmulas e entradas usadas são registradas por passo.
- Referência e versão ampla da política são rastreadas.
- O pacote consolidado informa `POLICY_VERSION` e data de geração.
- O memorial agrega os Ledgers do fluxo.

### O que permanece futuro

- versão do schema do projeto;
- versão/build do motor;
- manifesto, versão e hash do ruleset;
- `calculation_fingerprint` completo e identificador curto;
- separação estruturada entre entrada original e canônica;
- resultado computacional versus apresentado;
- modo/momento do arredondamento;
- vínculo persistível entre resultado e conjunto de regras.

Timestamps e UUIDs atuais não participarão do fingerprint lógico.

## Matriz de reprodutibilidade

A tabela assume que o relatório futuro inclui a proveniência relevante. O
`report_file_hash` sempre deriva dos bytes: ele só muda quando os bytes mudam.

| Mudança | `calculation_fingerprint` | `report_file_hash` | Justificativa |
| --- | --- | --- | --- |
| Nome do projeto | não | sim | Identificação não altera matemática, mas aparece no relatório. |
| Área | sim | sim | Entrada técnica e resultado mudam. |
| Perímetro | sim | sim | Pode alterar TUG e resultados. |
| Potência | sim | sim | Entrada direta do cálculo. |
| Quantidade | sim | sim | Multiplica potência declarada. |
| Tensão | sim | sim | Pode alterar corrente. |
| Parâmetro explícito do cálculo | sim | sim | Participa da identidade técnica e da proveniência exibida. |
| Ordem tecnicamente irrelevante | não | sim | Cálculo canônico ignora; bytes visuais podem mudar. |
| Ordem tecnicamente relevante | sim | sim | A sequência possui semântica declarada. |
| Versão do projeto/schema | sim | sim | Pode alterar interpretação e deve constar na proveniência. |
| Versão/build do motor | sim | sim | Identifica o executável lógico e deve constar no relatório futuro. |
| `ruleset_id` | sim | sim | Identifica a família de regras efetivamente usada. |
| `ruleset_version` | sim | sim | Exige recálculo e nova proveniência. |
| `ruleset_content_hash` | sim | sim | Conteúdo efetivo diferente não pode reutilizar cálculo. |
| Data/hora de geração | não | sim | Não muda cálculo, mas muda bytes se impressa. |
| Tema da interface | não | não | Não participa do cálculo nem do arquivo independente. |
| Caminho do arquivo | não | não | Metadado local externo ao conteúdo. |
| Nome do computador | não | não | Identificação do host não pertence ao cálculo nem ao arquivo por padrão. |
| Estado/metadado da sessão | não | não | Estado efêmero da interface não integra a proveniência técnica. |
| Formato visual do relatório | não | sim | Muda bytes, não matemática. |
| Metadado incorporado ao relatório | não | sim | Qualquer byte incorporado altera o hash do arquivo. |
| Versão do gerador do relatório | não | sim quando altera ou integra os bytes | Não muda a matemática; pode mudar o artefato final. |

Enquanto ambientes e cargas não tiverem IDs estáveis e enquanto a ordem puder
afetar identificação de circuitos, ela deve ser tratada como tecnicamente
relevante. Normalização de ordem só poderá ocorrer após prova e teste de que a
ordem não possui semântica.

## Decisões

- Criar futuramente um manifesto de metadados e conteúdo efetivo hasheável.
- Separar fingerprint de cálculo de hash de arquivo.
- Exigir recálculo explícito quando ruleset ou motor mudarem.
- Não sobrescrever silenciosamente resultados antigos.
- Canonicalizar Decimals por valor para fingerprint, sem alterar o JSON atual.
- Gerar/verificar JSON Schema a partir do Pydantic.
- Tratar cache como otimização descartável e invalidável.
- Evoluir o Ledger para proveniência completa em fase própria.
- Não reproduzir fontes normativas protegidas.

## Riscos e limitações

- O contrato ainda é documental e não impede divergência no runtime.
- A fronteira exata entre “regra” e “motor” precisa ser materializada na Fase
  23H.
- A versão `0.1.0` atual não identifica build/commit automaticamente.
- O JSON 1.0 não preserva arquivo bruto nem oferece migração.
- Nomes ainda funcionam como identificadores de ambientes/cargas.
- SHA-256 foi escolhido conceitualmente, mas payload, serialização e integração
  ainda não foram implementados.
- Hash não prova correção, autoria, conformidade ou validade normativa.
- Nenhuma regra foi validada oficialmente por esta fase.

## Itens adiados e próximos passos

- 23G: casos de referência independentes para entradas, fórmulas, resultados
  esperados, Ledgers, referências e fronteiras selecionadas; serão reutilizados
  na Fase 23H, mas não validam fingerprints ainda inexistentes.
- 23H: implementação do `RulesetManifest`, payload canônico e fingerprints,
  reutilizando os casos da Fase 23G.
- 23I: JSON Schema público, compatibilidade e migrações.
- 23J: tela “Revisar projeto”.
- 24A: sistema de alimentação e fases disponíveis.
- 24B: ligação e seleção de fases dos circuitos.
- 24C: corrente conforme o tipo de ligação.
- 24D: balanceamento manual de fases.
- 24E: sugestão determinística de balanceamento.

## Escopo preservado

Nenhum arquivo em `src/`, `tests/`, `.github/` ou `.streamlit/` foi alterado.
Não houve mudança em dependências, JSON, Ledger, cálculos, regras normativas,
relatórios, cache ou interface. A ADR 0009 e esta página definem somente o
contrato e as fases futuras.
