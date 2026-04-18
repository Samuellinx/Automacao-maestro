param(
    [switch]$HelpOnly
)

$ErrorActionPreference = "Stop"
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [Console]::OutputEncoding
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = (Resolve-Path (Join-Path $scriptDir "..")).Path
$agentMain = Join-Path $projectRoot "scripts/agent/main.py"
$loadEnvScript = Join-Path $projectRoot "scripts/load-agent-env.ps1"
$envFile = Join-Path $projectRoot ".agent.local.env"
$commandsDoc = Join-Path $projectRoot "agent/comandos-agente.md"
$promptsDoc = Join-Path $projectRoot "agent/prompts-prontos.md"
$agentReadme = Join-Path $projectRoot "agent/README.md"
$repoIndexPath = Join-Path $projectRoot "agent/repo_index.json"

$pythonCommand = if (Get-Command py -ErrorAction SilentlyContinue) {
    "py"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    "python"
} else {
    $null
}

function Test-Yes([string]$Value) {
    if ([string]::IsNullOrWhiteSpace($Value)) {
        return $false
    }

    return $Value.Trim().ToLowerInvariant() -in @("s", "sim", "y", "yes")
}

function Pause-Terminal([string]$Message = "Pressione Enter para continuar") {
    [void](Read-Host $Message)
}

function Require-Python() {
    if ($pythonCommand) {
        return $true
    }

    Write-Host ""
    Write-Host "Python nao encontrado. Instale 'py' ou 'python' no PATH antes de usar o agente." -ForegroundColor Red
    return $false
}

function Load-LocalEnv {
    param(
        [switch]$Quiet
    )

    if (-not (Test-Path -LiteralPath $envFile)) {
        throw "Arquivo de ambiente local nao encontrado: $envFile"
    }

    $loaded = @()
    foreach ($line in Get-Content -LiteralPath $envFile) {
        if ($line -match '^\s*$' -or $line -match '^\s*#') {
            continue
        }

        $name, $value = $line -split '=', 2
        if (-not $name -or $null -eq $value) {
            continue
        }

        $name = $name.Trim()
        $value = $value.Trim()

        if (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'"))) {
            $value = $value.Substring(1, $value.Length - 2)
        }

        Set-Item -Path "Env:$name" -Value $value
        $loaded += $name
    }

    if (-not $Quiet) {
        if ($loaded.Count -eq 0) {
            Write-Host "Nenhuma variavel foi carregada de $envFile"
        } else {
            Write-Host ("Variaveis carregadas: " + ($loaded -join ", "))
        }
    }
}

function Ensure-RepoIndex() {
    if (Test-Path -LiteralPath $repoIndexPath) {
        return $true
    }

    Write-Host ""
    Write-Host "Indice do projeto nao encontrado. Gerando agora..." -ForegroundColor Yellow
    return (Invoke-AgentCommand -AgentArgs @("build-index"))
}

function Get-SuiteCatalog() {
    if (-not (Ensure-RepoIndex)) {
        return @()
    }

    try {
        $indexData = Get-Content -LiteralPath $repoIndexPath -Raw | ConvertFrom-Json
    } catch {
        Write-Host "Nao foi possivel ler agent/repo_index.json. Rode a opcao 1 para reconstruir o indice." -ForegroundColor Yellow
        return @()
    }

    $suites = @($indexData.suites)
    if ($suites.Count -eq 0) {
        Write-Host "Nenhuma suite encontrada no indice atual." -ForegroundColor Yellow
        return @()
    }

    return $suites | Sort-Object number
}

function Show-Suites {
    param(
        [Parameter(Mandatory = $true)]
        [object[]]$Suites
    )

    Write-Host ""
    Write-Host "Suites disponiveis" -ForegroundColor Cyan

    $displayIndex = 1
    foreach ($suite in $Suites) {
        $caseCount = @($suite.cases).Count
        Write-Host ("{0}. [{1:D3}] {2} | alias: {3} | casos: {4}" -f $displayIndex, [int]$suite.number, $suite.name, $suite.alias, $caseCount)
        $displayIndex++
    }
}

function Select-Suite {
    param(
        [string]$Prompt = "Escolha a suite"
    )

    $suites = @(Get-SuiteCatalog)
    if ($suites.Count -eq 0) {
        return $null
    }

    while ($true) {
        Show-Suites -Suites $suites
        Write-Host ""
        Write-Host "Digite o numero da lista, o numero da suite, o alias ou o nome." -ForegroundColor DarkGray
        Write-Host "Exemplos: 3, 003, consulta, Consulta" -ForegroundColor DarkGray
        Write-Host "Digite 0 para cancelar." -ForegroundColor DarkGray
        $rawValue = Read-Host $Prompt

        if ([string]::IsNullOrWhiteSpace($rawValue)) {
            Write-Host "Escolha uma suite para continuar." -ForegroundColor Yellow
            continue
        }

        $value = $rawValue.Trim()
        if ($value -eq "0") {
            return $null
        }

        $selected = $null

        if ($value -match '^\d+$') {
            $numericValue = [int]$value

            if ($numericValue -ge 1 -and $numericValue -le $suites.Count) {
                $selected = $suites[$numericValue - 1]
            } else {
                $selected = $suites | Where-Object { [int]$_.number -eq $numericValue } | Select-Object -First 1
            }
        }

        if (-not $selected) {
            $selected = $suites | Where-Object {
                $_.alias -ieq $value -or
                $_.name -ieq $value -or
                $_.folder -ieq $value
            } | Select-Object -First 1
        }

        if ($selected) {
            Write-Host ("Suite selecionada: [{0:D3}] {1} ({2})" -f [int]$selected.number, $selected.name, $selected.alias) -ForegroundColor Green
            return $selected
        }

        Write-Host "Suite nao encontrada. Escolha um dos itens exibidos acima." -ForegroundColor Yellow
    }
}

function Invoke-AgentCommand {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$AgentArgs,
        [switch]$RequiresApi,
        [switch]$SuppressCommandEcho,
        [switch]$QuietEnv
    )

    if (-not (Require-Python)) {
        return $false
    }

    if (-not $SuppressCommandEcho) {
        Write-Host ""
        Write-Host ("Executando: {0} scripts/agent/main.py {1}" -f $pythonCommand, ($AgentArgs -join " ")) -ForegroundColor DarkGray
        Write-Host ""
    }

    if ($RequiresApi) {
        if (-not (Test-Path -LiteralPath $envFile)) {
            Write-Host "Arquivo .agent.local.env nao encontrado. Configure a chave antes de usar este workflow." -ForegroundColor Yellow
            return $false
        }

        Load-LocalEnv -Quiet:$QuietEnv
        & $pythonCommand $agentMain @AgentArgs | Out-Host
    } else {
        & $pythonCommand $agentMain @AgentArgs | Out-Host
    }

    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host ("Comando finalizado com erro. Exit code: {0}" -f $LASTEXITCODE) -ForegroundColor Red
        return $false
    }

    return $true
}
function Open-DocumentMenu {
    while ($true) {
        Write-Host ""
        Write-Host "Documentacao disponivel" -ForegroundColor Cyan
        Write-Host "1. Abrir comandos do agente"
        Write-Host "2. Abrir prompts prontos"
        Write-Host "3. Abrir README do agente"
        Write-Host "4. Abrir todos"
        Write-Host "0. Voltar"

        $choice = Read-Host "Escolha uma opcao"

        switch ($choice) {
            "1" {
                Start-Process notepad.exe $commandsDoc
                return
            }
            "2" {
                Start-Process notepad.exe $promptsDoc
                return
            }
            "3" {
                Start-Process notepad.exe $agentReadme
                return
            }
            "4" {
                Start-Process notepad.exe $commandsDoc
                Start-Process notepad.exe $promptsDoc
                Start-Process notepad.exe $agentReadme
                return
            }
            "0" {
                return
            }
            default {
                Write-Host "Opcao invalida." -ForegroundColor Yellow
            }
        }
    }
}

function Show-QuickHelp {
    Write-Host ""
    Write-Host "O que o IAI faz" -ForegroundColor Cyan
    Write-Host "1. Atualiza o indice do projeto com suites e casos."
    Write-Host "2. Sincroniza smoke, regressivo, config e arquivos auxiliares."
    Write-Host "3. Cria suite nova com numeracao e alias."
    Write-Host "4. Gera caso novo via IA a partir de suite, titulo e objetivo."
    Write-Host "5. Gera varios casos a partir de notas ou transcricao de video."
    Write-Host "6. Analisa falha de teste e propoe correcao."
    Write-Host "7. Mostra memoria recente, feedback e licoes."
    Write-Host "8. Registra feedback humano para o agente aprender."
    Write-Host "9. Regera o resumo de licoes aprendidas."
    Write-Host "10. Responde perguntas livres sobre o projeto como um chatbot tecnico."
    Write-Host ""
    Write-Host "O que voce precisa passar" -ForegroundColor Cyan
    Write-Host "- create-suite: nome; numero e alias sao opcionais."
    Write-Host "- create-case: suite, titulo e objetivo; notas extras sao opcionais."
    Write-Host "- video-to-tests: suite e arquivo .txt/.md com notas ou transcricao."
    Write-Host "- fix-failed-test: arquivo YAML alvo e texto ou arquivo da falha."
    Write-Host "- record-feedback: action_id, verdict e observacao."
    Write-Host "- chatbot: basta digitar a pergunta; o historico curto fica na mesma sessao."
    Write-Host ""
    Write-Host "Dica para uso simples" -ForegroundColor Cyan
    Write-Host "- O menu ja lista as suites existentes para voce escolher sem decorar alias."
    Write-Host "- Para criar testes a partir de video, primeiro gere uma anotacao ou transcricao em .txt/.md."
    Write-Host ""
    Write-Host ("Documentacao completa: {0}" -f $commandsDoc) -ForegroundColor DarkGray
}

function Show-Menu {
    Clear-Host

    $envStatus = if (Test-Path -LiteralPath $envFile) { "configurada" } else { "ausente" }
    $pythonStatus = if ($pythonCommand) { $pythonCommand } else { "nao encontrado" }

    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host "  IAI - INTERFACE EM CMD" -ForegroundColor Cyan
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host ("Projeto...........: {0}" -f $projectRoot)
    Write-Host ("Entrada...........: scripts\\agente.cmd")
    Write-Host ("Python............: {0}" -f $pythonStatus)
    Write-Host ("API local.........: {0} (.agent.local.env)" -f $envStatus)
    Write-Host ""
    Write-Host "1. Atualizar indice do projeto"
    Write-Host "2. Sincronizar referencias"
    Write-Host "3. Criar nova suite"
    Write-Host "4. Criar novo caso"
    Write-Host "5. Gerar casos a partir de video/notas"
    Write-Host "6. Corrigir teste com falha"
    Write-Host "7. Consultar memoria do agente"
    Write-Host "8. Registrar feedback"
    Write-Host "9. Regenerar licoes"
    Write-Host "10. Conversar com o projeto (chatbot)"
    Write-Host "11. Abrir documentacao"
    Write-Host "12. Ajuda rapida"
    Write-Host "0. Sair"
    Write-Host ""
}

function Handle-CreateSuite {
    $name = Read-Host "Nome da suite"
    if ([string]::IsNullOrWhiteSpace($name)) {
        Write-Host "Nome da suite e obrigatorio." -ForegroundColor Yellow
        return
    }

    $number = Read-Host "Numero da suite (Enter = proximo)"
    $alias = Read-Host "Alias da suite (Enter = automatico)"
    $apply = Read-Host "Aplicar no projeto agora? [s/N]"

    $args = @("create-suite", "--name", $name)
    if (-not [string]::IsNullOrWhiteSpace($number)) {
        $args += @("--number", $number.Trim())
    }
    if (-not [string]::IsNullOrWhiteSpace($alias)) {
        $args += @("--alias", $alias.Trim())
    }
    if (Test-Yes $apply) {
        $args += "--apply"
    }

    [void](Invoke-AgentCommand -AgentArgs $args)
}

function Handle-CreateCase {
    $suite = Select-Suite -Prompt "Suite para receber o novo caso"
    if (-not $suite) {
        Write-Host "Operacao cancelada." -ForegroundColor Yellow
        return
    }

    Write-Host ""
    Write-Host "Informe apenas o titulo funcional do caso, sem numero e sem .yaml." -ForegroundColor DarkGray
    Write-Host "Exemplo: Consulta-produtos-sem-resultado" -ForegroundColor DarkGray
    $title = Read-Host "Titulo do caso"
    $goal = Read-Host "Objetivo funcional"

    if ([string]::IsNullOrWhiteSpace($title) -or [string]::IsNullOrWhiteSpace($goal)) {
        Write-Host "Titulo e objetivo sao obrigatorios." -ForegroundColor Yellow
        return
    }

    $notesFile = Read-Host "Arquivo com notas extras (Enter = nenhum)"
    $exampleLimit = Read-Host "Quantidade de exemplos de referencia (Enter = 3)"
    $apply = Read-Host "Aplicar no projeto agora? [s/N]"

    $args = @(
        "create-case",
        "--suite", $suite.alias,
        "--title", $title.Trim(),
        "--goal", $goal.Trim()
    )

    if (-not [string]::IsNullOrWhiteSpace($notesFile)) {
        $args += @("--notes-file", $notesFile.Trim())
    }
    if (-not [string]::IsNullOrWhiteSpace($exampleLimit)) {
        $args += @("--example-limit", $exampleLimit.Trim())
    }
    if (Test-Yes $apply) {
        $args += "--apply"
    }

    [void](Invoke-AgentCommand -AgentArgs $args -RequiresApi)
}

function Handle-VideoToTests {
    $suite = Select-Suite -Prompt "Suite para receber os novos casos"
    if (-not $suite) {
        Write-Host "Operacao cancelada." -ForegroundColor Yellow
        return
    }

    Write-Host ""
    Write-Host "Esse workflow nao le .mkv/.mp4 diretamente." -ForegroundColor DarkYellow
    Write-Host "Passe um arquivo .txt ou .md com notas ou transcricao do video." -ForegroundColor DarkYellow
    $notesFile = Read-Host "Arquivo com notas/transcricao do video"

    if ([string]::IsNullOrWhiteSpace($notesFile)) {
        Write-Host "Arquivo de notas/transcricao e obrigatorio." -ForegroundColor Yellow
        return
    }

    $notesExtension = [System.IO.Path]::GetExtension($notesFile.Trim()).ToLowerInvariant()
    if ($notesExtension -in @(".mkv", ".mp4", ".avi", ".mov", ".wmv")) {
        Write-Host ""
        Write-Host "Arquivo de video detectado. O agente precisa de texto, nao do video bruto." -ForegroundColor Yellow
        Write-Host "Crie um .txt ou .md com o passo a passo do video e rode novamente." -ForegroundColor Yellow
        return
    }

    $exampleLimit = Read-Host "Quantidade de exemplos de referencia (Enter = 3)"
    $apply = Read-Host "Aplicar no projeto agora? [s/N]"

    $args = @(
        "video-to-tests",
        "--suite", $suite.alias,
        "--notes-file", $notesFile.Trim()
    )

    if (-not [string]::IsNullOrWhiteSpace($exampleLimit)) {
        $args += @("--example-limit", $exampleLimit.Trim())
    }
    if (Test-Yes $apply) {
        $args += "--apply"
    }

    [void](Invoke-AgentCommand -AgentArgs $args -RequiresApi)
}

function Handle-FixFailedTest {
    $target = Read-Host "Arquivo YAML alvo"
    if ([string]::IsNullOrWhiteSpace($target)) {
        Write-Host "Arquivo alvo e obrigatorio." -ForegroundColor Yellow
        return
    }

    $failureFile = Read-Host "Arquivo com a falha (Enter = digitar o texto manualmente)"
    $failureText = $null

    if ([string]::IsNullOrWhiteSpace($failureFile)) {
        $failureText = Read-Host "Texto bruto da falha"
        if ([string]::IsNullOrWhiteSpace($failureText)) {
            Write-Host "Informe a falha por arquivo ou texto." -ForegroundColor Yellow
            return
        }
    }

    $exampleLimit = Read-Host "Quantidade de exemplos correlatos (Enter = 3)"
    $apply = Read-Host "Aplicar no arquivo agora? [s/N]"

    $args = @("fix-failed-test", "--target", $target.Trim())
    if (-not [string]::IsNullOrWhiteSpace($failureFile)) {
        $args += @("--failure-file", $failureFile.Trim())
    } else {
        $args += @("--failure-text", $failureText.Trim())
    }
    if (-not [string]::IsNullOrWhiteSpace($exampleLimit)) {
        $args += @("--example-limit", $exampleLimit.Trim())
    }
    if (Test-Yes $apply) {
        $args += "--apply"
    }

    [void](Invoke-AgentCommand -AgentArgs $args -RequiresApi)
}

function Handle-ShowMemory {
    $suite = Read-Host "Filtrar por suite (Enter = todas)"
    $workflow = Read-Host "Filtrar por workflow (Enter = todos)"
    $limit = Read-Host "Quantidade de itens (Enter = 10)"

    $args = @("show-memory")
    if (-not [string]::IsNullOrWhiteSpace($suite)) {
        $args += @("--suite", $suite.Trim())
    }
    if (-not [string]::IsNullOrWhiteSpace($workflow)) {
        $args += @("--workflow", $workflow.Trim())
    }
    if (-not [string]::IsNullOrWhiteSpace($limit)) {
        $args += @("--limit", $limit.Trim())
    }

    [void](Invoke-AgentCommand -AgentArgs $args)
}

function Handle-RecordFeedback {
    $actionId = Read-Host "Action ID"
    $verdict = Read-Host "Verdict (accepted, rejected, improve)"

    if ([string]::IsNullOrWhiteSpace($actionId) -or [string]::IsNullOrWhiteSpace($verdict)) {
        Write-Host "Action ID e verdict sao obrigatorios." -ForegroundColor Yellow
        return
    }

    $notesFile = Read-Host "Arquivo com feedback (Enter = digitar o texto manualmente)"
    $args = @(
        "record-feedback",
        "--action-id", $actionId.Trim(),
        "--verdict", $verdict.Trim()
    )

    if (-not [string]::IsNullOrWhiteSpace($notesFile)) {
        $args += @("--notes-file", $notesFile.Trim())
    } else {
        $notes = Read-Host "Observacao do feedback"
        if ([string]::IsNullOrWhiteSpace($notes)) {
            Write-Host "Feedback precisa de observacao ou arquivo." -ForegroundColor Yellow
            return
        }
        $args += @("--notes", $notes.Trim())
    }

    [void](Invoke-AgentCommand -AgentArgs $args)
}

function Handle-ProjectChat {
    if (-not (Test-Path -LiteralPath $envFile)) {
        Write-Host "Arquivo .agent.local.env nao encontrado. Configure a chave antes de iniciar o chatbot." -ForegroundColor Yellow
        return
    }

    $sessionId = "chat_" + (Get-Date -Format "yyyyMMdd_HHmmss")

    function Show-ChatHeader {
        Clear-Host
        Write-Host "=============================================" -ForegroundColor Cyan
        Write-Host "  IAI - CHAT DO PROJETO" -ForegroundColor Cyan
        Write-Host "=============================================" -ForegroundColor Cyan
        Write-Host "Pergunte sobre suites, casos, comandos, arquivos e estrutura do repositorio." -ForegroundColor DarkGray
        Write-Host "Digite /sair para voltar ao menu." -ForegroundColor DarkGray
        Write-Host "Digite /nova para iniciar uma conversa limpa." -ForegroundColor DarkGray
        Write-Host "Digite /limpar para limpar a tela e continuar na mesma sessao." -ForegroundColor DarkGray
    }

    Show-ChatHeader

    while ($true) {
        Write-Host ""
        $question = Read-Host "Voce"

        if ([string]::IsNullOrWhiteSpace($question)) {
            continue
        }

        $normalized = $question.Trim().ToLowerInvariant()
        if ($normalized -eq "/sair") {
            return
        }
        if ($normalized -eq "/nova") {
            $sessionId = "chat_" + (Get-Date -Format "yyyyMMdd_HHmmss")
            Write-Host "Nova sessao iniciada." -ForegroundColor Green
            continue
        }
        if ($normalized -eq "/limpar") {
            Show-ChatHeader
            continue
        }

        Write-Host ""
        Write-Host "IAI:" -ForegroundColor Cyan
        Write-Host "Pensando..." -ForegroundColor DarkGray
        [void](Invoke-AgentCommand `
            -AgentArgs @("chat", "--question", $question, "--session-id", $sessionId, "--plain") `
            -RequiresApi `
            -SuppressCommandEcho `
            -QuietEnv
        )
        Write-Host ""
        Write-Host ("-" * 60) -ForegroundColor DarkGray
    }
}

if ($HelpOnly) {
    Show-Menu
    Show-QuickHelp
    exit 0
}

while ($true) {
    Show-Menu
    $choice = Read-Host "Escolha uma opcao"

    switch ($choice) {
        "1" {
            [void](Invoke-AgentCommand -AgentArgs @("build-index"))
            Pause-Terminal
        }
        "2" {
            [void](Invoke-AgentCommand -AgentArgs @("sync-references"))
            Pause-Terminal
        }
        "3" {
            Handle-CreateSuite
            Pause-Terminal
        }
        "4" {
            Handle-CreateCase
            Pause-Terminal
        }
        "5" {
            Handle-VideoToTests
            Pause-Terminal
        }
        "6" {
            Handle-FixFailedTest
            Pause-Terminal
        }
        "7" {
            Handle-ShowMemory
            Pause-Terminal
        }
        "8" {
            Handle-RecordFeedback
            Pause-Terminal
        }
        "9" {
            [void](Invoke-AgentCommand -AgentArgs @("rebuild-lessons"))
            Pause-Terminal
        }
        "10" {
            Handle-ProjectChat
            Pause-Terminal
        }
        "11" {
            Open-DocumentMenu
            Pause-Terminal
        }
        "12" {
            Show-QuickHelp
            Pause-Terminal
        }
        "0" {
            break
        }
        default {
            Write-Host ""
            Write-Host "Opcao invalida." -ForegroundColor Yellow
            Pause-Terminal
        }
    }
}
