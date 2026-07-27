# Fase 23H - RulesetManifest e fingerprints

## Objetivo

Implementar uma identidade reproduzível para o conjunto efetivo de regras, o
motor determinístico e as entradas técnicas de um cálculo. A fase concretiza
parte do contrato da ADR 0009 sem alterar cálculos, resultados, Calculation
Ledger, JSON 1.0, Streamlit, CSV ou relatórios existentes.

Um hash demonstra igualdade dos bytes canônicos usados no digest. Ele não
certifica correção matemática, autoria, segurança, conformidade normativa ou
implementação completa da ABNT NBR 5410.

## Estrutura

O núcleo genérico fica em `engineering/provenance/`:

- `canonical.py`: canonicalização determinística e SHA-256;
- `models.py`: modelos imutáveis de manifesto, motor e fingerprint;
- `engine.py`: identidade estável do motor;
- `fingerprint.py`: construção pura do fingerprint lógico;
- `file_hash.py`: SHA-256 dos bytes exatos de um arquivo;
- `residential.py`: extração das entradas técnicas do domínio e criação do
  fingerprint residencial;
- `__init__.py`: API pública do pacote.

A materialização específica fica em
`standards/nbr5410/ruleset_manifest.py`. Esse módulo contém somente payload,
parâmetros, fórmulas, referências, hash e manifesto. Ele não conhece a
proveniência do motor nem cria fingerprints de projetos. Engineering importa o
manifesto de Standards e as entidades do Domain para fazer essa composição.

## Manifesto residencial

O `RulesetManifest` inicial usa somente:

- `manifest_schema_version`;
- `ruleset_id`;
- `ruleset_version`;
- `source_reference`;
- `source_revision`;
- `ruleset_payload_schema_version`;
- `content_hash_algorithm`;
- `content_hash`;
- `status`.

O modelo usa `dataclass(frozen=True, slots=True)` e valida textos, algoritmo,
digest e estado. O status inicial é `draft`; a fase não o promove
automaticamente.

`source_reference` e `source_revision` identificam honestamente a política
interna versionada do repositório. Não alegam que uma fonte licenciada foi
incorporada nem que a NBR 5410 está integralmente implementada.

### Escopo efetivo

O payload residencial inclui apenas capacidades implementadas e usadas até a
corrente aparente:

- potência mínima de iluminação;
- quantidade e potência mínima de TUG;
- potência de cargas específicas;
- agregação por ambiente e projeto;
- divisão lógica de circuitos;
- corrente aparente;
- limites de segurança computacional pertinentes.

Fórmulas, parâmetros, taxonomias e referências compactas consumidas pelo motor
fazem parte do payload. Seleção de condutores não participa: a política padrão
continua bloqueada sem dados oficiais ou licenciados autorizados.

O `content_hash` é SHA-256 do payload efetivo. Nem o próprio `content_hash` nem
o `status` entram no material que produz esse digest.

Não existe um `dict` global público associado ao manifesto. O hash é calculado
uma vez sobre um snapshot privado e imutável de bytes canônicos. A função
`build_residential_ruleset_payload()` devolve uma nova estrutura independente
para inspeção; modificar essa cópia não altera o snapshot, o manifesto ou
chamadas posteriores.

O hash corrigido do ruleset é:

```text
cf6dec3473c29a56d5055e0dc585c05deb889f29cd11484e33fc6668a468d53f
```

Alterar somente o `RulesetStatus` não muda esse hash nem o fingerprint de
cálculo. O estado descreve o ciclo de revisão, não o conteúdo técnico.

### Resolução de tensão registrada

Para a corrente aparente, o payload descreve o comportamento já implementado:

1. usar a tensão informada diretamente no circuito;
2. na ausência dela, usar as tensões declaradas das cargas associadas somente
   quando forem unânimes;
3. na ausência de tensão nas cargas, usar a tensão padrão do projeto;
4. rejeitar o cálculo quando nenhuma tensão puder ser resolvida;
5. rejeitar o cálculo quando as cargas associadas tiverem tensões declaradas
   divergentes.

Essa descrição não cria regra elétrica nova; ela incorpora ao hash a resolução
existente em `engineering/currents/residential.py`.

## Formato canônico 1

A representação usa:

- UTF-8;
- `json.dumps` com chaves ordenadas, separadores compactos,
  `ensure_ascii=False` e `allow_nan=False`;
- `Decimal` em notação fixa, sem zeros fracionários sem significado;
- qualquer zero `Decimal`, inclusive `-0`, como `"0"`;
- rejeição de `float`, `NaN`, infinito e números fora da política de segurança;
- distinção explícita entre `bool` e `int`;
- mappings com chaves `str`;
- ordem determinística para conjuntos sem ordem técnica;
- preservação da ordem de sequências tecnicamente significativas.

Esta é uma canonicalização própria do EletroCopilot. Ela não implementa nem
alega implementar RFC 8785. A versão 1 também não realiza normalização Unicode;
textos visualmente equivalentes com sequências Unicode diferentes podem gerar
digests diferentes.

## Proveniência do motor

O objeto `EngineProvenance` registra:

- `engine_id = "eletrocopilot"`;
- `engine_version`, obtido de `eletrocopilot.__version__`;
- `engine_build = "engineering-core-1"`.

`ENGINE_BUILD` é um identificador lógico controlado no código. Seu incremento é
manual e deve ocorrer quando uma mudança do núcleo de engenharia precisar
distinguir resultados mesmo sem mudança da versão pública do pacote. Git,
timestamp, hostname, caminho local, sistema operacional e sessão não são
consultados em runtime.

## Fingerprint de cálculo

O payload lógico contém:

- versão e algoritmo do fingerprint;
- versão do schema do projeto informada pelo chamador;
- escopo do cálculo;
- entradas técnicas;
- identidade, versão e hash do ruleset;
- identidade, versão e build do motor;
- parâmetros explícitos.

O digest não participa do payload que gera a si próprio.

O adaptador residencial extrai do `Projeto` somente dados que os cálculos
atuais consomem. Nome e descrição do projeto, descrições, UUIDs, timestamps,
quadro, caminho, host, sistema operacional, sessão, tema e saídas renderizadas
ficam fora.

Nomes de ambientes e cargas permanecem porque hoje identificam associações nos
resultados. A ordem dos ambientes e das cargas também é técnica na versão 1:
ela influencia a sequência e a identificação de circuitos específicos. Ordem
de chaves e conjuntos sem significado técnico não altera o digest.

## Três identificadores distintos

| Identificador | Representa | Não representa |
| --- | --- | --- |
| `ruleset_content_hash` | payload efetivo de regras e parâmetros | entradas de um projeto |
| `calculation_fingerprint` | entradas técnicas + ruleset + motor + parâmetros | bytes de um relatório |
| `report_file_hash` | bytes exatos recebidos pela função | identidade lógica do cálculo |

`report_file_hash` é uma função pura e isolada. Ela aceita somente `bytes`, não
canonicaliza e não lê caminhos. Nenhum relatório atual foi alterado para usá-la.

## Testes e regressão

Os testes cobrem:

- imutabilidade e validação dos modelos;
- equivalência decimal, zero negativo, negativos seguros e rejeições;
- estabilidade de mappings e conjuntos;
- preservação de ordem técnica;
- mudança de digest por entrada, regra, versão ou build;
- exclusão de metadados não técnicos;
- hash exato de arquivo;
- correspondência do payload com políticas, fórmulas e referências reais;
- digests versionados para os oito casos independentes da Fase 23G;
- permanência do JSON 1.0 sem campos de proveniência;
- ausência de dependência de Presentation ou Infrastructure no núcleo.

As fórmulas e referências são verificadas dentro da seção correta de cada
capacidade. O teste não reúne todas as strings em um conjunto global: mover uma
fórmula ou referência para outra capacidade causa falha.

Os digests corrigidos dos casos 23G são:

| Caso | Fingerprint |
| --- | --- |
| `REF-SPECIFIC-UNIT-001` | `dddeceb2a9d9040f078746983d640447dd377c3dbee3d6e39fde46a2dc7310a0` |
| `REF-LOAD-SUM-001` | `f36fd2e1ac0df8d37de9c2d2ddd3aa2095e2ca24734ef5db547c2ce3fec281df` |
| `REF-LIGHTING-001` | `a64e12287b380f42ad10212a89d54865e95089eacc9d704f1178eb24030d7536` |
| `REF-TUG-QUANTITY-001` | `3e9b211e9027175e3eb11679064f7aaab12cb83bcdd90309982874cd3fccc161` |
| `REF-TUG-POWER-001` | `6daee7c00b2accfa7618342bd0cfc8d164328df5c557425515a12524427689eb` |
| `REF-CURRENT-001` | `e0e598688205a622a12bcf540e5cf2f483bf75f12cd28395e64b5f15745ec13b` |
| `REF-COMPOSITE-001` | `ab6720ae9a72cfba5ad4035cedfaf28ce32a83a0f556880a16c18a0971fd7c6d` |
| `REF-QUANTITY-MAX-001` | `145f599d1f7bb47d915b14f6e99566253cfd1079963380d5f6dda5b0029deab4` |

Esses digests são evidência de regressão, não validação oficial das regras ou
dos resultados elétricos.

## Compatibilidade e limitações

Esta fase adiciona objetos companheiros. Ela não:

- integra proveniência ao Calculation Ledger;
- persiste manifesto ou fingerprint no JSON;
- exibe proveniência na interface;
- altera CSV, snapshots ou relatórios;
- integra `report_file_hash` a artefatos;
- cria schema público ou migração;
- seleciona condutores;
- implementa disjuntores, queda de tensão ou novas regras normativas.

A integração ao Ledger, JSON ou interface exige fase própria e contrato de
compatibilidade. Mudanças futuras no payload devem atualizar a versão do
ruleset e os digests de regressão mediante revisão humana.

## Validação

A bateria focada corrigida aprovou 79 testes, incluindo os oito casos 23G e
seus Ledgers. A suíte completa aprovou 916 testes. Black, Ruff e MyPy passaram;
o MyPy analisou 151 arquivos. O MkDocs strict concluiu com sucesso, mantendo
somente o aviso upstream conhecido do Material for MkDocs sobre a futura versão
2.0. A verificação final do diff e a revisão humana permanecem obrigatórias
antes do commit.
