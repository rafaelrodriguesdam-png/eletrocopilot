# Tasks — EC-04

- [x] Confirmar main e reproduzir a alteração textual com código original.
- [x] Preparar proposta, requisitos, design e matriz de verificação.
- [x] Obter aprovação do contrato e da criação da branch específica.
- [x] Confirmar base atual e branch; executar testes focados existentes.
- [x] T1: adicionar regressões do helper e executar antes da correção (R1, R3).
- [x] T2: retirar a correção heurística de textos livres/mistos (R1, R3, R6).
- [x] T3: adaptar somente renderizadores/CSV afetados; manter proteção (R2, R4).
- [x] T4: testar relatórios reais com nomes, prefixos, URLs, Unicode e pontuação.
- [x] T5: comparar JSON, quantidades e potências para as mesmas entradas (R5).
- [x] T6: revisar snapshots e documentação; preparar diff/manifesto para revisão.

## Matriz requisito → evidência

| Requisito | Evidência planejada |
| --- | --- |
| R1 | Helper com cada caso reproduzido, caixa e Unicode |
| R2 | Memorial, materiais, consolidado, Ledger e CSV com nomes fictícios |
| R3 | Nome igual a rótulo, prefixo e palavra; rótulo interno traduzido separadamente |
| R4 | Suite existente de Markdown + regressão de URL/HTML/pipe/nome combinado |
| R5 | Igualdade de entradas JSON e resultados antes/depois da renderização |
| R6 | Diff de mensagens e snapshots revisado, sem mutação do motor |
| R7 | Diff de arquivos e invariantes de dependências/schema/cálculos |

## Validação após implementação

- [x] Testes focados com falha antes e sucesso depois
- [x] Black
- [x] Ruff
- [x] MyPy
- [x] Suite completa
- [x] MkDocs strict
- [x] Verificação de whitespace do diff
- [ ] QA local e revisão humana antes de commit
- [ ] Publicação e integração somente após aprovações específicas
- [ ] QA do beta após integração autorizada

## Stop rule

Parar se for necessário remodelar o Ledger, alterar cálculo, expandir para outro
achado ou mudar contratos não previstos. Evidências de teste não constituem
aprovação humana. Não executar Git mutável sem autorização específica.

## Execução de 28/10/2026

Contrato e criação da branch autorizados pelo usuário nesta conversa.
Branch remota confirmada no SHA base; implementação e revisão em snapshot local
isolado. Nenhum commit, push de conteúdo, PR ou integração foi realizado.

18 regressões falharam com o código original; 23 casos novos ao final.
Suíte final: 1482 passaram, 24 ignorados (PowerShell indisponível).
Black, Ruff, MyPy (244 arquivos), MkDocs strict e whitespace passaram.
QA local: AppTest na tela real e renderizadores reais; QA no beta aguarda integração.
