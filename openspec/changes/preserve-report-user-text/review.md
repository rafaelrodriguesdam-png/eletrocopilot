# Revisão EC-04 — preservação de texto nos relatórios

Data: 28/10/2026. Base: `4071f984acf86e63164cab66ec3ead1122a05786`.
Branch autorizada e confirmada: `fix/preserve-report-user-text`.
Estado: implementação local pronta para revisão humana antes de commit.

## Mudança

O formatador genérico agora preserva a frase recebida. A correção heurística de
acentos e a remoção de pontos repetidos foram retiradas. Nomes e endereços não
são reinterpretados. O escape Markdown permanece no limite de renderização.

Nas cargas específicas, o prefixo técnico é removido uma única vez, no início;
o nome que começa com outro prefixo permanece íntegro. Nomes contendo
`Circuito sugerido` e `(iluminacao)` não recebem traduções de estrutura.

As observações numéricas geradas de materiais mantêm unidades e formato brasileiro
somente quando o tipo/origem são os do motor e a observação inteira coincide com
o template numérico esperado. Texto desconhecido ou misto permanece literal.
Os dois avisos internos padrão do memorial mantêm acentuação por tradução exata
das constantes conhecidas. Isso não é aplicado aos nomes ou ao Ledger.

## Compatibilidade e limite visível

Algumas mensagens antigas do Ledger e de rastreabilidade agora aparecem em ASCII,
como são fornecidas pelo motor. Esse limite está previsto no contrato R6 e no
roteiro de QA; removê-lo exige tradução explícita da origem, não um corretor global.
Os dois snapshots foram revisados e comparados automaticamente: o diff altera
apenas acentuação, com estrutura, números, fórmulas e referências preservados.
As duas asserções antigas de proteção Markdown foram atualizadas apenas nos
prefixos internos agora literais; exigências de escape continuam iguais.

Domínio, aplicação, engenharia, normas, schemas, pyproject.toml, uv.lock e o código
CSV não foram alterados. O CSV herda a preservação pelo helper compartilhado.
JSON e resultados permanecem iguais antes/depois da renderização nos novos testes.

## Evidências

- Baseline focado existente passou antes da implementação.
- 18 regressões falharam com a implementação original, documentadas em log.
- 23 casos novos: helper literal, nomes nos três renderizadores/Ledger, prefixos,
  Unicode, pontuação, URL/Markdown, JSON/resultados, CSV, observação desconhecida e
  tela real de relatórios por AppTest.
- 26 testes passaram no conjunto final das novas regressões + tela de relatórios.
- Suíte completa: **1482 passaram, 24 ignorados**, em 72,81 s.
- Os 24 ignorados exigem PowerShell para scripts/git-flow.ps1.
- Black: 245 arquivos sem alterações pendentes de formatação.
- Ruff: sem problemas.
- MyPy: sem problemas em 244 arquivos.
- MkDocs strict: passou.
- Whitespace do diff: passou.

## Segurança e QA

Proteção de Markdown e neutralização de fórmulas CSV existentes continuam testadas.
Somente dados fictícios. Sem nova dependência, tabela normativa ou cálculo na UI.
QA local via renderizadores e AppTest passou; nenhum teste desta versão foi feito
no beta, pois ainda não houve publicação/integração.

## Próximas aprovações

O AGENTS.md exige revisão humana do contrato, branch, diff, matriz R1–R7,
testes, documentação e QA antes de commit. Este registro não aprova o próprio
trabalho. Solicitar autorização específica para commit e publicação de PR.
Integração à main e atualização do beta permanecem passos posteriores.
