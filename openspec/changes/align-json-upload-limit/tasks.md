# Tasks — EC-06

- [x] Confirmar base, divergência no código e observação anterior no beta.
- [x] Conferir opções disponíveis na documentação oficial e preparar contrato.
- [x] Aprovar contrato original e criar a branch específica.
- [x] Aprovar revisão de R3: margem de transporte=2, arquivo=1 MiB.
- [x] Confirmar base/branch; inspecionar unidade na versão fixada; rodar baseline.
- [x] T1: adicionar regressões de configuração/widget/texto e executar antes da correção (R2–R3).
- [x] T2: alinhar componente e TOML ao teto canônico sem alterar seu valor (R1–R3).
- [x] T3: validar bytes exatos, pré-leitura, pré-parse e preservação do estado (R1, R4–R5).
- [x] T4: conferir importação válida, invariantes e documentar QA (R5–R6).
- [x] Testes focados, suíte completa, Black, Ruff, MyPy e MkDocs strict.
- [x] Revisar diff, whitespace e matriz requisito/teste antes de commit.
- [ ] Publicação/integração somente após autorizações específicas.
- [ ] QA de orientação e importação pequena no beta após integração.

## Stop rule

Parar se exigir nova dependência, mudança de tamanho aceito, alteração de
schema ou expansão para confirmação de substituição de projeto. Não testar
consumo de memória ou upload ofensivo no beta.

## Evidências anteriores à implementação

- Main e branch no SHA aprovado; código e configuração produtivos intactos.
- Baseline do importador: 224 testes passaram.
- Streamlit 1.66.1: limite em bytes confirmado no código instalado.
- Rota real em fixture local: servidor=1 rejeita arquivo de 1 MiB por causa do
  envelope; servidor=2 admite o mesmo arquivo. Sem rede ou alteração de produção.
- Pausa conforme Stop rule resolvida: o usuário aprovou R3 revisado antes de editar código.

## Validação local concluída

233 testes focados; 1.507 testes completos passaram, com 24 ignorados por ausência
de PowerShell. Black, Ruff, MyPy, MkDocs strict e whitespace passaram. Ver matriz,
limites de QA e revisão do diff em review.md. Commit, PR e integração pendentes.
