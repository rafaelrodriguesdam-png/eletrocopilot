# Scripts

Esta pasta guarda automações locais de desenvolvimento e manutenção do
EletroCopilot.

## git-flow.ps1

Helper PowerShell para reduzir comandos manuais do fluxo Git:

```powershell
.\scripts\git-flow.ps1 verificar
.\scripts\git-flow.ps1 finalizar -Mensagem "feat: descricao da fase"
.\scripts\git-flow.ps1 integrar
```

O script exige uma confirmação em `finalizar` antes de preparar arquivos e criar
commit, e uma confirmação em `integrar` antes de checkout, pull, merge e push.
Ele não executa `reset`, `restore`, `clean`, push forçado, rebase automático ou
exclusão automática de branches.

Manual detalhado: `docs/fluxo-git-automatizado.md`.
