# Specification — EC-04

## Comportamento atual

Substituições de fragmentos para inserir acentos alteram palavras legítimas,
nomes, endereços e pontuação. O escape Markdown ocorre depois e não recupera
o texto perdido. O problema é de apresentação; não há evidência nesta análise
de mutação dos dados persistidos por este helper.

## Requisitos

- R1: texto livre e texto misto com valores do usuário não recebem correção
  ortográfica, alteração de caixa, substituição de fragmentos ou colapso de pontos.
- R2: nomes de projeto, ambiente e carga aparecem como cadastrados nos trechos
  afetados do memorial, materiais, consolidado e CSV; examinar os caminhos reais,
  inclusive contexto/título do Ledger e descrição de carga específica.
- R3: rótulos/códigos internos têm tradução somente em campos de origem conhecida.
  Prefixos gerados podem ser formatados separadamente; o sufixo de usuário é
  preservado integralmente. Não procurar o nome dentro de uma frase por heurística.
- R4: preservar a política existente de escape Markdown: texto visível literal,
  neutralização de links/imagens/HTML/autolinks, pipes seguros, sem escape duplo.
  A normalização existente de quebras/tabulações nesse escape permanece permitida.
- R5: manter números, unidades, fórmulas, decisões e identificadores técnicos.
  O conteúdo de domínio e o JSON exportado permanecem idênticos para a mesma entrada.
- R6: mensagens internas afetadas são revisadas; somente rótulos de origem
  inequívoca podem ser acentuados. Textos dinâmicos sem estrutura para separar o
  nome permanecem fiéis à origem; não ampliar esta fase para remodelar o Ledger.
- R7: sem novas dependências, migração, alteração normativa ou cálculo na UI.

## Critérios de aceitação

- [x] Casos da tabela da proposta não são corrompidos em campos livres/mistos.
- [x] Nome que coincide com palavra do antigo dicionário também é preservado.
- [x] Caixa, Unicode, acentos preexistentes, reticências e pontuação são preservados.
- [x] Nome de carga com `Circuito sugerido`, `(iluminacao)` ou prefixo técnico não
      sofre substituição interna como se fosse estrutura do relatório.
- [x] Endereços fictícios preservam o texto; Markdown mantém neutralização de links.
- [x] Regressão usa renderizadores reais, além do helper, com nomes fictícios.
- [x] JSON antes/depois de renderizar é igual; potências e quantidades são iguais.
- [x] Regressões existentes de Markdown e CSV continuam passando sem enfraquecer testes.
- [x] Snapshots são revisados por diff: só correções textuais previstas são aceitas.
- [x] Testes focados, suite completa, Black, Ruff, MyPy e MkDocs estrito passam.
- [x] QA local verifica nomes no relatório/Ledger.
- [ ] QA posterior no beta após integração autorizada.

## Estados e erros

Sem estado novo, mudança de assinatura ou validação adicional de entrada.
Textos antes válidos permanecem válidos. Nenhuma tentativa de adivinhar a intenção
ortográfica do autor. A proteção de saída existente continua independente.

## Compatibilidade

Manter formato JSON 1.4, conteúdo de entradas, cálculos, estrutura das seções,
circuitos e plano de ligações. Mudanças nos textos visíveis limitam-se a remover
corrupção e a formatar rótulos internos comprovadamente conhecidos.

## Registro de aprovação e verificação

Contrato aprovado pelo usuário em 28/10/2026, junto da criação da branch
`fix/preserve-report-user-text`. Implementação local concluída; publicação e
integração não estão incluídas nesta aprovação. Evidências em `review.md`.
