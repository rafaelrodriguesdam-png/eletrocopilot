# ADR 0009 - Política de versionamento, proveniência e reprodutibilidade

Status: Aceita

Data: 2026-07-22

## Contexto

O EletroCopilot já possui cálculos determinísticos, referências compactas no
Calculation Ledger, uma versão textual da política residencial e JSON local com
`schema_version` 1.0. Também existe uma assinatura imutável dos dados da
interface para detectar resultados desatualizados.

Esses mecanismos ainda não formam um contrato completo de reprodutibilidade:

- a versão `POLICY_VERSION` identifica a política de forma ampla, mas não é um
  manifesto imutável do conteúdo efetivamente usado;
- regras e parâmetros estão parcialmente centralizados em políticas e
  parcialmente incorporados aos algoritmos;
- o Ledger registra referências, fórmulas e valores, mas não registra versão do
  motor, hash do conjunto de regras ou fingerprint do cálculo;
- a assinatura da interface não é persistida, não é um digest do cálculo e não
  deve ser confundida com prova de proveniência;
- o JSON não possui JSON Schema público versionado nem migrações;
- representações decimais numericamente equivalentes ainda podem produzir
  strings JSON diferentes;
- não existe cache de cálculo, mas futuras otimizações precisam evitar o reuso
  de resultado com regras ou versões incompatíveis.

O projeto continua sendo um MVP acadêmico. Esta decisão não declara validação
oficial de regras, conformidade completa com a ABNT NBR 5410 ou
reprodutibilidade já implementada.

No estado atual, o exportador produz uma serialização determinística própria,
com Decimals em strings de notação fixa. O importador aceita também números JSON
e strings numéricas seguras. Essa compatibilidade de entrada não é
canonicalização RFC 8785 e não transforma todas as formas aceitas no formato
canônico de exportação.

## Decisão

### 1. Conjuntos de regras serão identificados por manifesto

Uma futura implementação deverá representar cada conjunto publicável de regras
por um `RulesetManifest` com metadados, no mínimo:

- `manifest_schema_version`;
- `ruleset_id`;
- `ruleset_version`;
- `source_reference`;
- `source_revision`;
- `ruleset_payload_schema_version`;
- `content_hash_algorithm`;
- `content_hash`;
- `status`;
- `reviewed_at`;
- `effective_from`, somente quando confirmado;
- `notes` ou `justification`, quando necessário.

Os status admitidos inicialmente serão `draft`, `internally_reviewed`,
`approved_for_use` e `retired`. `approved_for_use` significa autorização
interna e limitada ao escopo declarado; não significa homologação da ABNT,
certificação externa ou conformidade completa. O termo isolado `verified` não
será usado.

`ruleset_id` será estável para a família de regras. `ruleset_version` será
imutável para um conteúdo publicado: qualquer alteração efetiva exigirá nova
versão. `source_reference` e `source_revision` registrarão somente a referência
permitida e a revisão consultada, sem reproduzir conteúdo protegido.

### 2. O hash deve representar o conteúdo efetivo das regras

`content_hash` deverá ser calculado sobre uma representação canônica do pacote
de regras e parâmetros efetivamente consumido pelo motor. Ele não poderá ser
apenas o hash dos metadados do manifesto, pois isso não prova quais valores,
classificações, seletores ou fórmulas versionadas produziram o resultado.

O manifesto não incluirá seu próprio `content_hash` no material hasheado.
`ruleset_payload_schema_version` declarará a versão do formato canônico e a
representação autodescritiva inicial usará
`content_hash_algorithm: sha256` e `content_hash: <digest hexadecimal>`. Quando
uma fonte for licenciada, o hash abrangerá somente dados que o projeto esteja
autorizado a parametrizar e armazenar, nunca o PDF, texto integral ou tabela
privada da fonte.

O estado atual ainda não oferece um pacote canônico completo para esse hash.
Criá-lo pertence à Fase 23H.

### 3. Cálculo lógico e arquivo de relatório terão hashes distintos

O futuro `calculation_fingerprint` identificará a combinação lógica de:

- `fingerprint_schema_version`;
- `fingerprint_algorithm`, inicialmente `sha256`;
- `fingerprint_digest`, em hexadecimal;
- `project_schema_version`;
- entradas técnicas relevantes em forma canônica;
- `ruleset_id`;
- `ruleset_version`;
- `ruleset_content_hash`;
- `engine_version` e `engine_build`, quando disponível;
- parâmetros explícitos usados no cálculo.

Não participarão do `calculation_fingerprint`: data e hora de geração, caminho
local, nome do computador, estado visual do Streamlit, IDs temporários, ordem
puramente visual e metadados de sessão. O nome do projeto é identificação
humana e não altera a matemática; nomes de ambientes e cargas continuam
relevantes enquanto forem os identificadores estáveis usados para associar
entradas e resultados.

O `report_file_hash` representará os bytes exatos do artefato final. Ele poderá
mudar por data, formatação, ordem visual ou metadados do arquivo mesmo quando o
`calculation_fingerprint` permanecer igual. Um hash não substitui o outro.
Algoritmo e digest do fingerprint serão armazenados separadamente para evitar
dependência de um algoritmo implícito.

### 4. Mudança de regra exige recálculo explícito

Um cálculo permanecerá ligado ao manifesto e à versão do motor usados. Nova
versão ou novo `content_hash` deverá invalidar qualquer resultado reutilizável e
exigir recálculo explícito. Resultados anteriores não serão silenciosamente
reescritos como se tivessem sido produzidos pelas regras novas.

Quando existir persistência, o resultado antigo deverá conservar sua
proveniência ou ser arquivado conforme política própria. Esta ADR não implementa
histórico ou banco de dados.

### 5. Decimais terão forma canônica de valor separada da entrada original

A forma canônica futura para fingerprints deverá:

- usar notação fixa, sem notação científica;
- remover zeros fracionários finais;
- representar qualquer zero, inclusive zero negativo, como `0`;
- respeitar previamente os limites de `numeric_safety.py`;
- não preservar escala lexical como parte da identidade matemática;
- preservar separadamente o texto original apenas quando esse dado for
  necessário para auditoria ou UX.

Assim, `10`, `10.0`, `10.00` e `1E+1` terão a mesma representação canônica de
valor. Essa decisão não muda o JSON 1.0 atual, que usa formato fixo mas pode
preservar zeros finais. Qualquer alteração no contrato público será tratada na
Fase 23I.

O Ledger futuro deverá diferenciar entrada original, valor canônico usado,
resultado computacional e valor apresentado, conforme a ADR 0008.
Entre a entrada original e a forma canônica futura existem o `Decimal` validado
pela política de segurança e a representação usada pelo cálculo. A
canonicalização ocorre somente depois de `numeric_safety.py`, não introduz
arredondamento nem precisão global e não substitui a formatação visual.

### 6. Pydantic será a fonte do JSON Schema público

O futuro `project-1.0.schema.json` representará o formato canônico exportado e
será gerado ou verificado a partir dos modelos Pydantic. O importador poderá
aceitar formas adicionais documentadas e testadas separadamente. O repositório
manterá um snapshot versionado e testes detectarão divergência; não haverá um
segundo contrato manual independente.

`JsonProjectFileModel.model_json_schema()` não representa automaticamente todo
o contrato executável. `BeforeValidator`, `AfterValidator`, `model_validator` e
validações externas ao Pydantic hoje cobrem positividade e segurança de
Decimals, temperatura, quantidade, nomes após `strip`, cardinalidade de
ambientes/cargas, tamanho em bytes e profundidade. A Fase 23I poderá precisar
personalizar o schema gerado para tornar explícitas as restrições
representáveis.

O ciclo de versões deverá incluir `$schema`, `$id`, exemplos válidos e
inválidos, rejeição explícita de versão desconhecida e migrações somente nos
sentidos suportados. A importação deverá preservar o arquivo original antes de
qualquer migração, quando esse mecanismo existir. Testes deverão provar que
todo documento exportado valida no schema, todo documento válido no schema é
aceito pelo importador, restrições representáveis aparecem no artefato,
divergências são detectadas e formas permissivas adicionais têm cobertura
separada.

Validação estrutural por JSON Schema/Pydantic não equivale a coerência elétrica
nem a validação normativa.

### 7. Cache nunca será fonte oficial de resultados

Todo resultado deverá ser reproduzível com cache vazio. Uma futura chave ou
invalidação de cache deverá considerar entradas canônicas, versão e hash das
regras e versão do motor.

Arquivos não confiáveis não serão desserializados de cache. Objetos mutáveis de
projeto não serão compartilhados globalmente entre usuários. `ttl` e
`max_entries` deverão ser avaliados para qualquer cache futuro. Mudança de regra
nunca poderá reutilizar resultado antigo.

Nos padrões pesquisados no repositório, não existe `st.cache`,
`st.cache_data`, `st.cache_resource`, `functools.cache`,
`functools.lru_cache` nem cache manual de resultados de engenharia.
`st.session_state` guarda estado por sessão e resultados temporários, mas não é
fonte oficial de reprodutibilidade. Essa conclusão não abrange caches externos
do navegador, plataforma ou bibliotecas.

### 8. O Ledger evoluirá para registrar proveniência completa

Uma evolução futura do Ledger deverá poder registrar:

- versão do schema do projeto;
- versão/build do motor;
- `ruleset_id`, `ruleset_version` e `ruleset_content_hash`;
- `calculation_fingerprint` completo e identificador curto de exibição;
- entradas canônicas relevantes;
- fórmula;
- resultado computacional antes da apresentação;
- valor apresentado e regra de arredondamento;
- referência e justificativa.

UUIDs e timestamps atuais continuarão úteis para auditoria, mas não participarão
da identidade lógica do cálculo.

## Relação com a ADR 0008

A ADR 0008 define `Decimal` como tipo canônico das grandezas físicas, separa
precisão de cálculo de arredondamento visual e propõe rastrear entrada, resultado
e apresentação. Esta ADR acrescenta versionamento, canonicalização para
identidade, proveniência de regras e distinção entre fingerprint lógico e hash
de arquivo.

Nenhuma das duas ADRs define regra normativa de arredondamento ou nova precisão
global.

## Alternativas rejeitadas

- Usar apenas `POLICY_VERSION`: não identifica o conteúdo efetivo nem impede
  reutilização da mesma versão com dados diferentes.
- Usar a assinatura atual do Streamlit: ela é uma estrutura de frescor da UI,
  não contém motor/ruleset e preserva ordens atuais.
- Hashear apenas o manifesto: comprova metadados, não as regras consumidas.
- Hashear o PDF normativo: expõe uma dependência protegida e não identifica a
  parametrização autorizada efetivamente usada.
- Usar somente o hash do relatório: mistura conteúdo técnico com formatação e
  metadados do arquivo.
- Manter JSON Schema manual separado dos modelos: cria duas fontes sujeitas a
  divergência.
- Migrar automaticamente qualquer versão: pode reinterpretar ou sobrescrever
  dados sem suporte explícito.
- Tratar cache como persistência: compromete auditoria e isolamento de sessões.

## Consequências positivas

- Permite demonstrar com quais entradas, regras e motor um cálculo foi feito.
- Torna mudanças de regras visíveis e exige recálculo consciente.
- Separa identidade técnica de detalhes do arquivo apresentado.
- Cria um caminho seguro para JSON Schema e migrações futuras.
- Evita que cache ou estado de interface sejam tratados como fonte oficial.
- Mantém referências licenciadas sem copiar conteúdo protegido.

## Consequências negativas e riscos

- Será necessário definir uma serialização canônica do pacote de regras.
- Versões de motor e ruleset precisarão de governança de publicação.
- Alterações no JSON público exigirão compatibilidade e exemplos versionados.
- O Ledger precisará evoluir sem quebrar relatórios existentes.
- Ordem técnica versus ordem visual terá de ser classificada por agregado.
- Um hash prova igualdade de bytes canônicos, não correção técnica, autoria,
  conformidade normativa ou ausência de falhas.

## Limites e itens não implementados

Esta ADR não implementa `RulesetManifest`, hashes, JSON Schema, migrações,
histórico, cache, nova canonicalização decimal ou campos no Ledger. O JSON 1.0,
a assinatura de frescor, os cálculos e os relatórios permanecem inalterados.

## Fases futuras

- Fase 23G: casos independentes de entradas, fórmulas, resultados, Ledgers,
  referências e fronteiras; serão reutilizados na Fase 23H sem validar
  fingerprints ainda inexistentes.
- Fase 23H: implementação do `RulesetManifest` e dos fingerprints.
- Fase 23I: JSON Schema público, compatibilidade e migrações suportadas.
- Fase 23J: tela “Revisar projeto”.
- Fase 24A: sistema de alimentação e fases disponíveis.
- Fase 24B: ligação e seleção de fases dos circuitos.
- Fase 24C: corrente conforme o tipo de ligação.
- Fase 24D: balanceamento manual de fases.
- Fase 24E: sugestão determinística de balanceamento.
