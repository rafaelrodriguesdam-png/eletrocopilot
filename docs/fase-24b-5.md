# Fase 24B-5 — persistência e versionamento das ligações

## Objetivo

A Fase 24B-5 fecha a Fase 24B adicionando persistência versionada ao
plano manual de ligações de circuitos criado nas etapas anteriores.

O escopo continua estritamente estrutural. A fase não calcula corrente
pela ligação escolhida, não seleciona fases automaticamente, não realiza
balanceamento e não dimensiona polos ou proteções.

## Contexto

As etapas anteriores estabeleceram:

- 24B-1: contrato estrutural imutável de ligação;
- 24B-2: plano associado deterministicamente à divisão e à topologia
  da alimentação;
- 24B-3: estado reproduzível e mecanismo independente de frescor;
- 24B-4: interface manual Streamlit com plano parcial em sessão;
- 24B-5: persistência JSON do contrato estabilizado.

A persistência precisa preservar escolhas manuais sem transformar um
plano antigo em plano válido silenciosamente.

## 24B-5A — codec estrutural

O codec de persistência do plano fica isolado em:

`src/eletrocopilot/presentation/streamlit/json_connections.py`.

Ele converte entre o contrato interno `PlanoLigacoesCircuitos` e uma
representação JSON estritamente estrutural.

O contrato persistido mantém:

- assinatura SHA-256 da identidade da divisão;
- assinatura SHA-256 da topologia da alimentação;
- identificador explícito de cada circuito;
- fases utilizadas;
- uso ou não de neutro.

Os digests persistidos utilizam o formato SHA-256 canônico em lowercase.

Identificadores de circuito com whitespace externo não são aceitos como
forma canônica.

A desserialização não seleciona fases, não corrige associações e não
recalcula assinaturas persistidas.

## 24B-5B — JSON 1.2

O contrato público do projeto evolui para JSON `1.2`.

Arquivos suportados:

- `1.0`;
- `1.1`;
- `1.2`.

A evolução é dirigida:

`1.0 -> 1.1 -> 1.2`.

As migrações históricas não inventam um plano de ligações. Um documento
antigo continua representando somente os dados que efetivamente possuía.

No JSON `1.2`, `plano_ligacoes_circuitos` é opcional.

Quando não existe plano persistido, o campo deve ser omitido. `null`
explícito não representa uma segunda forma equivalente do contrato e é
rejeitado.

O schema público é:

`schemas/eletrocopilot-project-1.2.schema.json`.

A documentação do contrato corrente está em:

`docs/json-schema-projeto-1.2.md`.

O schema histórico `1.1` permanece congelado.

## Compatibilidade da API de importação

A nova função:

`import_streamlit_project_bundle_from_json(...)`

devolve conjuntamente:

- `StreamlitProjectInput`;
- `PlanoLigacoesCircuitos | None`.

A API histórica:

`import_streamlit_project_from_json(...)`

continua disponível e retorna apenas o projeto, preservando os chamadores
anteriores.

## 24B-5C — integração com a sessão Streamlit

A interface passa a importar e exportar o plano manual junto com o projeto.

Na importação, projeto e plano são preparados juntos para o próximo
rerun.

Antes de restaurar o plano importado, o carregamento normal do projeto:

- limpa resultados calculados anteriores;
- limpa a assinatura de resultados;
- limpa eventual plano anterior;
- limpa estado visual do editor.

Depois disso, somente o plano realmente presente no JSON é restaurado.

Assim, importar um arquivo sem plano remove corretamente qualquer plano
que estivesse na sessão anterior.

## Frescor após importação

Persistir um plano não significa declarar que ele continua válido para
qualquer estado futuro do projeto.

As assinaturas persistidas são preservadas e o mecanismo já definido nas
Fases 24B-2 e 24B-3 continua sendo a autoridade para determinar o frescor.

Um plano importado pode portanto aparecer como:

- `Atualizado`; ou
- `Desatualizado`.

Um plano com assinatura antiga não é atualizado nem recriado
silenciosamente durante a importação.

Após gerar novamente os resultados, sua classificação é obtida pelo
mecanismo normal de comparação com a divisão e a alimentação atuais.

## Exportação

A exportação JSON inclui:

- dados de entrada do projeto;
- sistema de alimentação, quando declarado;
- critérios já persistidos pelo contrato;
- plano manual de ligações, quando existente.

Ela não persiste:

- resultados calculados;
- memorial renderizado;
- relatório;
- gráficos;
- cache;
- objetos transitórios da sessão;
- estado visual dos widgets.

## Interface

Os textos da interface foram atualizados para refletir que a ligação
manual dos circuitos às fases já existe.

Proteções, queda de tensão e demais cálculos elétricos posteriores
continuam explicitamente fora do escopo da Fase 24B.

## Fora do escopo

A Fase 24B-5 não implementa:

- cálculo da corrente conforme a ligação;
- resolução elétrica da tensão pela ligação;
- seleção automática de fases;
- balanceamento manual ou automático de potência entre fases;
- sugestão automática de balanceamento;
- número de polos de disjuntores;
- dimensionamento ou coordenação de proteção;
- DR ou RCBO;
- DPS;
- queda de tensão;
- seção final de condutores;
- novas regras normativas.

Esses itens permanecem para as fases posteriores do roadmap.

## Testes

A cobertura da fase inclui:

- round-trip do codec estrutural;
- validação de SHA-256 canônico;
- identificadores de circuito canônicos;
- rejeição de conteúdo inválido;
- contrato Pydantic do JSON `1.2`;
- JSON Schema público `1.2`;
- preservação dos contratos históricos `1.0` e `1.1`;
- migração dirigida sem criação de plano;
- ausência de plano distinta de `null` explícito;
- importação de projeto com plano;
- importação sem plano limpando plano anterior;
- restauração do plano na sessão;
- plano importado atualizado;
- plano importado obsoleto permanecendo `Desatualizado`;
- regressão da interface manual da 24B-4.

## Resultado

Com a 24B-5, a Fase 24B fica concluída no escopo de ligação estrutural
explícita dos circuitos:

- contrato;
- plano;
- identidade;
- frescor;
- interface manual;
- persistência versionada.

Isso não torna completos os cálculos elétricos derivados da ligação.

A próxima evolução é a Fase 24C: corrente conforme o tipo de ligação.
