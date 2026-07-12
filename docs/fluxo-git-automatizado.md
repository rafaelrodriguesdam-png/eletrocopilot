# Fluxo Git automatizado

## Objetivo

O script `scripts/git-flow.ps1` reduz comandos repetitivos de Git no
EletroCopilot sem transformar o processo em uma ação silenciosa. Ele ajuda a
verificar a branch atual, finalizar uma fase com validação completa e integrar
uma branch de fase na `main` por fast-forward.

O script não substitui revisão humana. Antes de confirmar qualquer ação, revise
o que será feito.

## Pré-requisitos

- Windows PowerShell ou PowerShell compatível.
- Git instalado.
- `uv` no PATH ou runtime local do projeto em `work/uv-runtime/Scripts/uv.exe`.
- Repositório clonado localmente.

O script procura primeiro:

```text
C:\Program Files\Git\cmd\git.exe
```

Se esse caminho não existir, usa `Get-Command git`.

## Abrir o PowerShell na raiz

```powershell
cd "C:\Users\Rafael\Desktop\Projeto integrador"
```

Os comandos abaixo devem ser executados na raiz do repositório.

## Ação verificar

```powershell
.\scripts\git-flow.ps1 verificar
```

Esta ação é somente leitura. Ela mostra:

- raiz do repositório;
- branch atual;
- aviso se estiver na `main`;
- `git status`;
- arquivos modificados, staged, removidos e não rastreados;
- `git diff --stat`;
- `git diff --check`;
- `git diff --cached --stat`;
- `git diff --cached --check`;
- últimos cinco commits;
- relação da branch atual com `main`, quando possível.

Ela não executa `git add`, commit, checkout, merge, pull, push, Black ou qualquer
comando que modifique o estado do repositório.

## Ação finalizar

```powershell
.\scripts\git-flow.ps1 finalizar `
  -Mensagem "feat: descricao da fase"
```

Esta ação valida a fase e cria commit na branch atual.

Ela recusa execução na `main`, recusa mensagem vazia e encerra sem erro quando
não há alterações para finalizar.

Antes de preparar arquivos, executa:

```powershell
uv run black .
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run mkdocs build --strict
git diff --check
```

Depois da validação, o script mostra novamente o status e pede confirmação antes
de executar a sequência de finalização:

```powershell
git add --all
git diff --cached --check
git commit -m "<mensagem>"
```

O script faz uma única pergunta:

```text
Adicionar os arquivos e criar o commit? [S/N]
```

Se a resposta for aceita, ele prepara arquivos, confere o staged e cria o
commit com a mensagem recebida em `-Mensagem`. Ele não faz checkout, merge ou
push nesta ação.

## Ação integrar

```powershell
.\scripts\git-flow.ps1 integrar
```

Esta ação integra a branch atual na `main`.

Ela recusa execução na `main`, exige árvore completamente limpa e exige que a
branch tenha pelo menos um commit próprio em relação à `main`.

Antes de trocar de branch, mostra:

```powershell
git log main..HEAD --oneline
```

O script faz uma única pergunta antes de qualquer `checkout`, `pull`, `merge` ou
`push`:

```text
Integrar a branch na main e enviar ao GitHub? [S/N]
```

Após confirmação explícita, executa:

```powershell
git checkout main
git pull --ff-only origin main
git merge --ff-only <branch-da-fase>
git push origin main
```

## Confirmações

As ações `finalizar` e `integrar` fazem uma pergunta cada. As respostas aceitas
são:

```text
S
SIM
CONFIRMAR
```

A confirmação ignora maiúsculas/minúsculas e espaços externos. Exemplos válidos:
`s`, `SIM`, `Confirmar` e `  sim  `.

Qualquer outra resposta cancela a ação.

## Cancelamentos

Se cancelar `finalizar`, nada é adicionado e nenhum commit é criado.

Se cancelar `integrar`, o script não troca de branch, não faz pull, não faz
merge e não faz push.

O script não executa `reset`, `restore` ou `clean` para desfazer
automaticamente nenhum estado. Se uma falha ocorrer depois de `git add`, ele
interrompe claramente e deixa a revisão manual para o usuário.

## Falhas

Se qualquer comando falhar, o script interrompe imediatamente. Ele não tenta
contornar erro de teste, erro de Git, falha de fast-forward ou falha de push.

## Revisar arquivos staged

```powershell
git status
git diff --cached --stat
git diff --cached
```

## Continuidade manual

O script mostra comandos manuais quando uma etapa foi cancelada e ainda há algo
a fazer. Ele não desfaz mudanças automaticamente.

## Limitações

- Não abre Pull Request.
- Não apaga branch de fase.
- Não resolve conflito.
- Não faz merge que não seja fast-forward.
- Não substitui revisão técnica.
- Não valida manualmente a interface Streamlit.
- Não verifica o resultado do GitHub Actions após o push.

## Comandos que o script nunca executa

- `git reset`;
- `git restore`;
- `git clean`;
- `git push --force`;
- `git push -f`;
- `git merge` sem `--ff-only`;
- `git pull` sem `--ff-only`;
- rebase automático;
- stash automático;
- exclusão automática de branch;
- `Invoke-Expression`;
- `--no-verify`.

## Conferir a main após integração

```powershell
git status
git branch --show-current
git log --oneline -5
```

## Conferir GitHub Actions

Depois de um push para `main`, abra o repositório privado no GitHub e confira a
aba `Actions`. O workflow `CI` deve rodar Black, Ruff, MyPy, Pytest e MkDocs.

GitHub Actions valida o código, mas não faz deploy e não publica a interface.

## Revisão humana

Mesmo com o script, revise:

- se o escopo da fase foi respeitado;
- se não há arquivo sensível;
- se a documentação foi atualizada quando necessário;
- se os testes cobrem o comportamento alterado;
- se não houve mudança indevida no motor, cálculos ou interface.
