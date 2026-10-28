# Design — EC-04

## Base e isolamento

Snapshot local separado `fix_ec04`, copiado da versão integrada de EC-03.
Nenhuma referência Git foi criada ou alterada nesta preparação.
Branch proposta: `fix/preserve-report-user-text`, base
`4071f984acf86e63164cab66ec3ead1122a05786`.

## Arquivos candidatos

- `src/eletrocopilot/infrastructure/reports/formatting.py`
- `src/eletrocopilot/infrastructure/reports/markdown.py`
- `src/eletrocopilot/infrastructure/reports/materials_markdown.py`
- `src/eletrocopilot/infrastructure/reports/consolidated_markdown.py`
- `src/eletrocopilot/presentation/streamlit/csv_export.py` (somente chamadas afetadas)
- Testes unitários dos helpers/CSV, integração dos renderizadores e snapshots afetados.

## Fluxo proposto

1. Inventariar cada chamada e distinguir texto interno, texto livre e texto misto.
2. Remover o papel de corretor heurístico do caminho genérico de frases. O helper
   genérico preserva a entrada ou é removido onde redundante; não usar regex de
   palavras como substituto para definir a origem do texto.
3. Manter `format_friendly_label` e traduções explícitas de códigos internos.
4. Separar prefixos/tipos internos das descrições de nomes nos renderizadores.
   Quando o DTO fornece apenas uma descrição pronta, preservar o texto misto;
   se houver prefixo gerado conhecido, consumir uma única vez no início e preservar
   o resto. Não aplicar `.replace()` global em uma descrição que contém nomes.
5. Manter o escape Markdown no limite de saída e a política CSV existente.
6. Comparar renderização, entradas e resultados para os mesmos dados fictícios.

## Arquitetura

Somente apresentação de relatórios e sua orquestração. Sem alterações no motor,
domínio, DTO, Ledger persistido ou assinaturas. Conteúdo derivado permanece fora
do JSON. A acentuação de mensagens antigas não justifica mudar a engenharia.

## Alternativas rejeitadas

- Troca por palavra inteira: não distingue palavras de nomes próprios.
- Correção por IA/dicionário: indeterminismo e alteração de conteúdo do usuário.
- Corrigir o Markdown pronto: mistura estrutura com conteúdo e desfaz proteção.
- Aplicar dicionário de frases a qualquer string: uma string do usuário pode
  coincidir com qualquer frase interna.

## Reversão

Reverter somente o diff desta fase em branch própria, após aprovação das ações
Git. Nenhuma migração ou recuperação de dados é necessária.
