# EC-04 — Preservar nomes e textos nos relatórios

## Problema confirmado

Base: main `4071f984acf86e63164cab66ec3ead1122a05786` (PR #62 integrado).
O helper `format_report_sentence` aplica substituições parciais sucessivas e
remove pontos repetidos. Recebe tanto mensagens internas como textos compostos
com nomes do usuário. A apresentação deixa de corresponder ao cadastro.

Reprodução com a função original:

| Entrada | Saída atual incorreta |
| --- | --- |
| Sala de estar | Sala de estár |
| Nesta fase | Nestá fase |
| automaticamente | automáticamente |
| Ventilador Logica 2 | Ventilador Lógica 2 |
| Sala... estar | Sala. estár |
| https://exemplo.invalid/area/instalacao?fase=esta | https://exemplo.invalid/área/instalação?fase=está |

## Resultado esperado

Preservar o conteúdo cadastrado nas saídas, mantendo o escape seguro de Markdown.
Rótulos internos podem ter apresentação própria quando sua origem for explícita;
um nome jamais deve ser corrigido por inferência de palavra, frase ou caixa.

## Escopo

- Formatador compartilhado e pontos de chamada que recebem texto misto.
- Memorial, materiais, relatório consolidado e CSV que usam esses helpers.
- Testes de regressão de conteúdo e de proteção Markdown.
- Documentação da política de apresentação literal.

## Fora do escopo

Cálculos, regras elétricas, modelos, schemas/JSON, assinaturas, dependências,
fuso horário (EC-05), uploader (EC-06), proteção da branch (EC-07), revisão
ortográfica geral e mudanças de autenticação/hospedagem.

## Riscos

Uma troca para palavras inteiras também altera nomes válidos. Uma tabela por
frase aplicada a texto arbitrário continua ambígua. Retirar as substituições
pode revelar mensagens ASCII antigas; corrigir somente os rótulos internos
identificados, sem converter o conteúdo interpolado. Testes não podem ocultar
regressões atualizando snapshots indiscriminadamente.

## Aprovação necessária

Proposta preparada para revisão; implementação ainda não iniciada.
Solicitar aprovação deste contrato e da criação da branch
`fix/preserve-report-user-text` a partir do SHA base. Commit, push/PR e integração
continuam sujeitos às aprovações próprias do AGENTS.md.
