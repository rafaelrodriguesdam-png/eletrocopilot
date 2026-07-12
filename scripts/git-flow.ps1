param(
    [Parameter(Position = 0)]
    [string]$Acao,

    [string]$Mensagem
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$OutputEncoding = [System.Text.UTF8Encoding]::new()
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()

$MainBranch = "main"
$AcceptedConfirmationTexts = @("S", "SIM", "CONFIRMAR")

function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Cyan
}

function Write-Ok {
    param([string]$Message)
    Write-Host "[OK] $Message" -ForegroundColor Green
}

function Write-WarningMessage {
    param([string]$Message)
    Write-Host "[ATENÇÃO] $Message" -ForegroundColor Yellow
}

function Write-ErrorMessage {
    param([string]$Message)
    Write-Host "[ERRO] $Message" -ForegroundColor Red
}

function Write-Cancelled {
    param([string]$Message)
    Write-Host "[CANCELADO] $Message" -ForegroundColor Yellow
}

function Write-Confirmed {
    param([string]$Message)
    Write-Host "[CONFIRMADO] $Message" -ForegroundColor Green
}

function Write-ActionFinished {
    Write-Host "A ação terminou. O PowerShell está pronto para um novo comando."
}

function Show-Usage {
    Write-Host "Uso:"
    Write-Host "  .\scripts\git-flow.ps1 verificar"
    Write-Host '  .\scripts\git-flow.ps1 finalizar -Mensagem "mensagem"'
    Write-Host "  .\scripts\git-flow.ps1 integrar"
}

function Resolve-GitExecutable {
    $preferred = "C:\Program Files\Git\cmd\git.exe"
    if (Test-Path -LiteralPath $preferred) {
        return $preferred
    }

    $command = Get-Command git -ErrorAction SilentlyContinue
    if ($null -ne $command) {
        return $command.Source
    }

    throw "Git não foi localizado. Instale o Git ou confira o caminho padrão."
}

function Resolve-UvExecutable {
    param([string]$RepoRoot)

    $command = Get-Command uv -ErrorAction SilentlyContinue
    if ($null -ne $command) {
        Write-Info "uv localizado no PATH: $($command.Source)"
        return $command.Source
    }

    $candidates = @(
        (Join-Path $RepoRoot "work\uv-runtime\Scripts\uv.exe"),
        (Join-Path $RepoRoot ".venv\Scripts\uv.exe"),
        (Join-Path $RepoRoot "work\uv-runtime\bin\uv"),
        (Join-Path $RepoRoot ".venv\bin\uv")
    )

    foreach ($candidate in $candidates) {
        if (Test-Path -LiteralPath $candidate) {
            Write-Info "uv localizado no projeto: $candidate"
            return $candidate
        }
    }

    throw "uv não foi localizado. Nenhum ambiente novo será criado automaticamente."
}

function Invoke-NativeResult {
    param(
        [string]$Executable,
        [string[]]$Arguments
    )

    $output = @(& $Executable @Arguments 2>&1 | ForEach-Object { $_.ToString() })
    $exitCode = $LASTEXITCODE
    return [pscustomobject]@{
        ExitCode = $exitCode
        Output   = $output
    }
}

function Invoke-Required {
    param(
        [string]$Executable,
        [string[]]$Arguments,
        [string]$Description
    )

    Write-Info $Description
    & $Executable @Arguments
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) {
        throw "Comando falhou com código $exitCode`: $Executable $($Arguments -join ' ')"
    }
}

function Invoke-RequiredCapture {
    param(
        [string]$Executable,
        [string[]]$Arguments,
        [string]$Description
    )

    Write-Info $Description
    $result = Invoke-NativeResult -Executable $Executable -Arguments $Arguments
    if ($result.Output.Count -gt 0) {
        $result.Output | ForEach-Object { Write-Host $_ }
    }
    else {
        Write-Host "(sem saída)" -ForegroundColor DarkGray
    }

    if ($result.ExitCode -ne 0) {
        throw "Comando falhou com código $($result.ExitCode)`: $Executable $($Arguments -join ' ')"
    }

    return $result.Output
}

function Test-GitSuccess {
    param(
        [string]$Git,
        [string[]]$Arguments
    )

    $result = Invoke-NativeResult -Executable $Git -Arguments $Arguments
    return $result.ExitCode -eq 0
}

function Get-GitOutput {
    param(
        [string]$Git,
        [string[]]$Arguments,
        [string]$Description
    )

    return Invoke-RequiredCapture `
        -Executable $Git `
        -Arguments $Arguments `
        -Description $Description
}

function Get-RepositoryRoot {
    param([string]$Git)

    $output = @(Get-GitOutput `
        -Git $Git `
        -Arguments @("rev-parse", "--show-toplevel") `
        -Description "Localizando raiz do repositório.")
    if ($output.Count -eq 0) {
        throw "Não foi possível localizar a raiz do repositório Git."
    }
    return $output[0].Trim()
}

function Get-CurrentBranch {
    param([string]$Git)

    $output = @(Get-GitOutput `
        -Git $Git `
        -Arguments @("branch", "--show-current") `
        -Description "Identificando branch atual.")
    if ($output.Count -eq 0 -or [string]::IsNullOrWhiteSpace($output[0])) {
        throw "Não foi possível identificar a branch atual."
    }
    return $output[0].Trim()
}

function Get-StatusLines {
    param([string]$Git)

    $result = Invoke-NativeResult -Executable $Git -Arguments @("status", "--porcelain=v1")
    if ($result.ExitCode -ne 0) {
        throw "Não foi possível ler o status do Git."
    }
    return ,$result.Output
}

function Test-WorkingTreeHasChanges {
    param([string]$Git)
    return (Get-StatusLines -Git $Git).Count -gt 0
}

function Test-StagedChanges {
    param([string]$Git)

    $result = Invoke-NativeResult `
        -Executable $Git `
        -Arguments @("diff", "--cached", "--quiet", "--exit-code")
    if ($result.ExitCode -eq 0) {
        return $false
    }
    if ($result.ExitCode -eq 1) {
        return $true
    }
    throw "Não foi possível verificar alterações preparadas."
}

function Show-List {
    param(
        [string]$Title,
        [string[]]$Items
    )

    Write-Info $Title
    if ($Items.Count -eq 0) {
        Write-Host "  (nenhum)" -ForegroundColor DarkGray
        return
    }

    foreach ($item in $Items) {
        Write-Host "  - $item"
    }
}

function Show-StatusGroups {
    param([string]$Git)

    $statusLines = Get-StatusLines -Git $Git
    $modified = New-Object System.Collections.Generic.List[string]
    $staged = New-Object System.Collections.Generic.List[string]
    $added = New-Object System.Collections.Generic.List[string]
    $removed = New-Object System.Collections.Generic.List[string]
    $untracked = New-Object System.Collections.Generic.List[string]

    foreach ($line in $statusLines) {
        if ($line.StartsWith("?? ")) {
            $untracked.Add($line.Substring(3))
            continue
        }

        if ($line.Length -lt 4) {
            continue
        }

        $state = $line.Substring(0, 2)
        $path = $line.Substring(3)
        if ($state[0] -ne " ") {
            $staged.Add($path)
        }
        if ($state.Contains("M") -or $state.Contains("R") -or $state.Contains("C")) {
            $modified.Add($path)
        }
        if ($state.Contains("A")) {
            $added.Add($path)
        }
        if ($state.Contains("D")) {
            $removed.Add($path)
        }
    }

    Show-List -Title "Arquivos modificados:" -Items $modified.ToArray()
    Show-List -Title "Arquivos staged:" -Items $staged.ToArray()
    Show-List -Title "Arquivos adicionados:" -Items $added.ToArray()
    Show-List -Title "Arquivos removidos:" -Items $removed.ToArray()
    Show-List -Title "Arquivos não rastreados:" -Items $untracked.ToArray()
}

function Show-GitCommand {
    param(
        [string]$Git,
        [string[]]$Arguments,
        [string]$Title
    )

    Write-Info $Title
    Write-Host "git $($Arguments -join ' ')" -ForegroundColor DarkGray
    $result = Invoke-NativeResult -Executable $Git -Arguments $Arguments
    if ($result.Output.Count -gt 0) {
        $result.Output | ForEach-Object { Write-Host $_ }
    }
    else {
        Write-Host "(sem saída)" -ForegroundColor DarkGray
    }

    if ($result.ExitCode -ne 0) {
        throw "Comando Git falhou com código $($result.ExitCode)."
    }
}

function Request-ExplicitConfirmation {
    param([string]$Message)

    Write-WarningMessage "$Message [S/N]"
    $answer = Read-Host
    $normalized = $answer.Trim().ToUpperInvariant()
    if ($AcceptedConfirmationTexts -contains $normalized) {
        Write-Confirmed "Ação confirmada pelo usuário."
        return $true
    }

    Write-Cancelled "Ação cancelada pelo usuário."
    return $false
}

function Show-BranchRelationToMain {
    param(
        [string]$Git,
        [string]$Branch
    )

    if (-not (Test-GitSuccess -Git $Git -Arguments @("rev-parse", "--verify", "--quiet", $MainBranch))) {
        Write-WarningMessage "Branch main não encontrada para comparação local."
        return
    }

    if ($Branch -eq $MainBranch) {
        Write-Info "Branch atual é a main."
        return
    }

    Show-GitCommand `
        -Git $Git `
        -Arguments @("rev-list", "--left-right", "--count", "$MainBranch...HEAD") `
        -Title "Relação da branch atual com main:"
}

function Invoke-ValidationSuite {
    param(
        [string]$Uv,
        [string]$Git
    )

    Write-Info "Iniciando validação completa."
    Invoke-Required -Executable $Uv -Arguments @("run", "black", ".") -Description "uv run black ."
    Invoke-Required -Executable $Uv -Arguments @("run", "ruff", "check", ".") -Description "uv run ruff check ."
    Invoke-Required -Executable $Uv -Arguments @("run", "mypy", "src", "tests") -Description "uv run mypy src tests"
    Invoke-Required -Executable $Uv -Arguments @("run", "pytest") -Description "uv run pytest"
    Invoke-Required -Executable $Uv -Arguments @("run", "mkdocs", "build", "--strict") -Description "uv run mkdocs build --strict"
    Show-GitCommand -Git $Git -Arguments @("diff", "--check") -Title "git diff --check após validação:"
}

function Invoke-VerifyAction {
    param(
        [string]$Git,
        [string]$RepoRoot,
        [string]$Branch
    )

    Write-Info "Ação atual: verificar"
    Write-Info "Raiz do repositório: $RepoRoot"
    Write-Info "Branch atual: $Branch"
    if ($Branch -eq $MainBranch) {
        Write-WarningMessage "Você está na main."
    }
    else {
        Write-Info "Tipo de branch: branch de fase."
    }

    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status:"
    Show-StatusGroups -Git $Git
    Show-GitCommand -Git $Git -Arguments @("diff", "--stat") -Title "git diff --stat:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--check") -Title "git diff --check:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--cached", "--stat") -Title "git diff --cached --stat:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--cached", "--check") -Title "git diff --cached --check:"
    Show-GitCommand -Git $Git -Arguments @("log", "--oneline", "-5") -Title "Últimos cinco commits:"
    Show-BranchRelationToMain -Git $Git -Branch $Branch
    Write-Ok "Verificação concluída. Nenhuma alteração foi realizada."
}

function Invoke-FinalizeAction {
    param(
        [string]$Git,
        [string]$RepoRoot,
        [string]$Branch,
        [string]$CommitMessage
    )

    Write-Info "Ação atual: finalizar"
    Write-Info "Branch atual: $Branch"
    if ($Branch -eq $MainBranch) {
        throw "A ação finalizar não pode ser executada na main."
    }
    if ([string]::IsNullOrWhiteSpace($CommitMessage)) {
        throw "Mensagem de commit vazia não é permitida."
    }
    if (-not (Test-WorkingTreeHasChanges -Git $Git)) {
        Write-Ok "Não há alterações para finalizar."
        return
    }

    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--stat") -Title "git diff --stat:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--check") -Title "git diff --check antes da validação:"
    Show-StatusGroups -Git $Git

    $uv = Resolve-UvExecutable -RepoRoot $RepoRoot
    Invoke-ValidationSuite -Uv $uv -Git $Git

    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status após validação:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--stat") -Title "git diff --stat após validação:"
    Show-StatusGroups -Git $Git

    Write-Info "Mensagem do commit: $CommitMessage"
    Write-Info "Resumo: executar git add --all, conferir staged e criar commit na branch $Branch."
    if (-not (Request-ExplicitConfirmation -Message "Adicionar os arquivos e criar o commit?")) {
        Write-Cancelled "Nenhuma alteração foi adicionada e nenhum commit foi criado."
        return
    }

    Invoke-Required -Executable $Git -Arguments @("add", "--all") -Description "Executando git add --all."
    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status após git add:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--cached", "--stat") -Title "git diff --cached --stat:"
    Show-GitCommand -Git $Git -Arguments @("diff", "--cached", "--check") -Title "git diff --cached --check:"

    if (-not (Test-StagedChanges -Git $Git)) {
        throw "Não há alterações staged. Commit não será criado."
    }

    Invoke-Required -Executable $Git -Arguments @("commit", "-m", $CommitMessage) -Description "Criando commit."
    Write-Ok "Commit criado."
    Write-Info "Branch atual: $Branch"
    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status final:"
    Show-GitCommand -Git $Git -Arguments @("log", "--oneline", "-3") -Title "Últimos três commits:"
}

function Invoke-IntegrateAction {
    param(
        [string]$Git,
        [string]$Branch
    )

    Write-Info "Ação atual: integrar"
    if ($Branch -eq $MainBranch) {
        throw "A ação integrar deve ser executada a partir de uma branch de fase."
    }
    if (Test-WorkingTreeHasChanges -Git $Git) {
        throw "A árvore não está limpa. Finalize ou descarte manualmente antes de integrar."
    }
    if (-not (Test-GitSuccess -Git $Git -Arguments @("rev-parse", "--verify", "--quiet", $MainBranch))) {
        throw "Branch main não encontrada."
    }

    $countOutput = @(Get-GitOutput `
        -Git $Git `
        -Arguments @("rev-list", "--count", "$MainBranch..HEAD") `
        -Description "Verificando commits próprios da branch.")
    $ownCommitCount = [int]$countOutput[0]
    if ($ownCommitCount -le 0) {
        throw "A branch atual não possui commit próprio em relação à main."
    }

    Write-Info "Branch de origem: $Branch"
    Write-Info "Destino: $MainBranch"
    Show-GitCommand -Git $Git -Arguments @("log", "$MainBranch..HEAD", "--oneline") -Title "Commits que serão integrados:"
    Write-Info "Resumo: trocar para main, atualizar com pull --ff-only, integrar por merge --ff-only e enviar origin/main."

    if (-not (Request-ExplicitConfirmation -Message "Integrar a branch na main e enviar ao GitHub?")) {
        Write-Cancelled "Integração cancelada antes de trocar de branch."
        return
    }

    Invoke-Required -Executable $Git -Arguments @("checkout", $MainBranch) -Description "Trocando para main."
    Invoke-Required -Executable $Git -Arguments @("pull", "--ff-only", "origin", $MainBranch) -Description "Atualizando main com fast-forward."

    if (-not (Test-GitSuccess -Git $Git -Arguments @("merge-base", "--is-ancestor", $MainBranch, $Branch))) {
        throw "A branch de fase não pode ser integrada por fast-forward."
    }

    Invoke-Required -Executable $Git -Arguments @("merge", "--ff-only", $Branch) -Description "Integrando branch por fast-forward."
    Show-GitCommand -Git $Git -Arguments @("branch", "--show-current") -Title "Branch atual:"
    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status após merge:"
    Show-GitCommand -Git $Git -Arguments @("log", "--oneline", "-5") -Title "Últimos cinco commits:"

    Invoke-Required -Executable $Git -Arguments @("push", "origin", $MainBranch) -Description "Enviando main para origin/main."
    Write-Ok "main local enviada para origin/main."
    Show-GitCommand -Git $Git -Arguments @("branch", "--show-current") -Title "Branch atual:"
    Show-GitCommand -Git $Git -Arguments @("status", "--short", "--branch") -Title "git status final:"
    Show-GitCommand -Git $Git -Arguments @("log", "--oneline", "-5") -Title "Últimos cinco commits:"
}

try {
    if ([string]::IsNullOrWhiteSpace($Acao)) {
        Show-Usage
        exit 1
    }

    if ($Acao -notin @("verificar", "finalizar", "integrar")) {
        Write-ErrorMessage "Ação desconhecida: $Acao"
        Show-Usage
        exit 1
    }

    $git = Resolve-GitExecutable
    Write-Info "Git localizado: $git"
    $repoRoot = Get-RepositoryRoot -Git $git
    Set-Location -LiteralPath $repoRoot
    $branch = Get-CurrentBranch -Git $git

    switch ($Acao) {
        "verificar" {
            Invoke-VerifyAction -Git $git -RepoRoot $repoRoot -Branch $branch
        }
        "finalizar" {
            Invoke-FinalizeAction `
                -Git $git `
                -RepoRoot $repoRoot `
                -Branch $branch `
                -CommitMessage $Mensagem
        }
        "integrar" {
            Invoke-IntegrateAction -Git $git -Branch $branch
        }
    }
    Write-ActionFinished
}
catch {
    Write-ErrorMessage $_.Exception.Message
    Write-ActionFinished
    exit 1
}
