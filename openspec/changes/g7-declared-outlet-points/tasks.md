# Plano de implementação e validação

## Preparação realizada

- [x] Ler a revisão do usuário e identificar o item 5 como requerendo alteração.
- [x] Conferir o head remoto da PR #51 e as instruções do repositório.
- [x] Rastrear mínimo de TUG, cargas declaradas, divisão de circuitos e JSON.
- [x] Identificar ausência de editor de pontos e ambiguidade de `Carga.quantidade`.
- [x] Preparar proposta, contrato de dados, design e mapa de testes.
- [x] Aprovação humana do contrato pelo usuário em 20/10/2026 antes da implementação.

## Tarefas implementadas

1. Domínio e DTO: campos R1/R4, validações estruturais e conversões.
   Testes: tipos estritos, limites, espaços, preservação de entradas.
2. Motor e Ledger: resolução única de quantidade/origem, potência e reconciliação.
   Testes: R3/R5/R6/R7/R8 e casos de seis/sete pontos, sem dupla contagem.
3. Proveniência: entradas, manifesto e versão da política.
   Testes: R10, invalidação de resultados e bloqueio de sugestões obsoletas.
4. JSON 1.4: schema, migração e importação/exportação.
   Testes: R9, cadeia histórica, round trip, cargas preservadas, nulos explícitos.
5. UI: cadastro/edição dos totais e justificativa, erros e rótulos de estimativa.
   AppTests: entradas, cálculo, bloqueios, edição, importação e exportação.
6. Relatórios/CSV: resultados prontos e justificativa, sem recalcular.
   Integração/snapshots: mesmo total e potência do motor; origem da quantidade.
7. Documentação e fechamento: limites, regras de migração, requisito por teste,
   diff revisável e evidências do head final.

## Verificações antes de publicação

- [x] Testes focados do motor e Ledger.
- [x] Testes de identidade, compatibilidade e AppTest.
- [x] Black, Ruff e MyPy.
- [x] Suíte completa em Python 3.13.
- [x] MkDocs estrito e diff sem erros de whitespace.
- [x] Revisão do diff e autorização para commit/push pelo usuário em 20/10/2026.
- [x] CI #166 aprovada no head a713727.
- [ ] Reavaliação humana do item 5 após as correções.

## Parada

A implementação foi publicada na PR #52 e a CI foi aprovada.
A PR permanece em rascunho. A entrega não fecha a G7 nem representa integração
na branch de base ou em main.
Parar para decisão humana se o significado de ponto declarado ou o tratamento
das cargas antigas divergir deste contrato, conforme AGENTS.md e o fluxo OpenSpec.

## Evidência final local

Em 20/10/2026, validação com Python 3.13.16: 1.408 testes aprovados e
24 ignorados; Black, Ruff, MyPy e MkDocs estrito aprovados. O patch foi
verificado contra a base e não possui erros de whitespace. Os schemas
históricos 1.0 a 1.3 permanecem inalterados. Os 55 novos casos de regressão
incluem cozinha integrada, legado, interface, persistência e identidades.

## Publicação e validação remota

- Commit publicado: `a713727931bc44a2f9b9bda46730584300756076`.
- [PR #52](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/52),
  em rascunho, baseada na branch da PR #51.
- [CI #166](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/39442045413):
  **1.432 testes aprovados**, sem testes ignorados; importação da interface,
  Black, Ruff, MyPy e MkDocs estrito aprovados.
- Os 55 arquivos publicados foram conferidos pelos hashes dos blobs Git.
- Reavaliação humana do item 5 e parecer normativo final continuam pendentes.
  Nenhum merge foi realizado.
