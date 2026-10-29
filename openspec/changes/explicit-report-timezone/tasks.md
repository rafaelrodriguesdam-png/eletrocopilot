# Tasks — EC-05

- [x] Confirmar base e reproduzir duas representações do mesmo instante.
- [x] Preparar contrato, design e plano de testes.
- [x] Obter aprovação do contrato e da criação da branch específica.
- [x] Confirmar base/branch e executar testes focados existentes.
- [x] T1: adicionar regressões de UTC, UTC-03, +05:30, naive, offset indefinido,
  None, minutos e viradas de data; executar antes da correção (R1–R3).
- [x] T2: implementar política somente no helper central (R1–R3, R5).
- [x] T3: conferir relatório real e imutabilidade de `gerado_em` (R4).
- [x] T4: revisar snapshot e documentar UTC/horários desconhecidos (R5).
- [x] Testes focados e suíte completa.
- [x] Black, Ruff, MyPy e MkDocs strict.
- [x] Diff, whitespace e invariantes de domínio/JSON/dependências (R6).
- [ ] Revisão humana antes do commit.
- [ ] Publicação e integração após autorizações específicas.
- [ ] QA do beta após integração.

## Limite

Não implementar sem aprovação do contrato. Parar em expansão de escopo,
necessidade de nova dependência ou alteração dos timestamps técnicos.

## Evidência local

Base e branch conferidas; contrato e criação da branch aprovados na conversa.
88 testes de baseline passaram antes da alteração. 14 falhas reproduziram a
regressão antes da correção, incluindo uma asserção existente fortalecida.
16 casos novos ao final. Suíte completa: 1498 passaram e 24 foram ignorados
por falta de PowerShell. Black, Ruff, MyPy e MkDocs passaram.
Nenhum commit, PR ou integração foi realizado nesta fase.
