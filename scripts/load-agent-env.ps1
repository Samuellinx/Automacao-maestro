param(
    [string]$EnvFile = ".agent.local.env",
    [switch]$Quiet,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Command
)

$ErrorActionPreference = "Stop"

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

$initialEnvPath = if ([System.IO.Path]::IsPathRooted($EnvFile)) {
    $EnvFile
} else {
    Join-Path $projectRoot $EnvFile
}

if (
    -not (Test-Path -LiteralPath $initialEnvPath) -and
    $EnvFile -ne ".agent.local.env" -and
    $EnvFile -notmatch '\.env$'
) {
    $Command = @($EnvFile) + $Command
    $EnvFile = ".agent.local.env"
}

$envPath = if ([System.IO.Path]::IsPathRooted($EnvFile)) {
    $EnvFile
} else {
    Join-Path $projectRoot $EnvFile
}

if (-not (Test-Path -LiteralPath $envPath)) {
    throw "Arquivo de ambiente local nao encontrado: $envPath"
}

$loaded = @()

foreach ($line in Get-Content -LiteralPath $envPath) {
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
        Write-Host "Nenhuma variavel foi carregada de $envPath"
    } else {
        Write-Host ("Variaveis carregadas: " + ($loaded -join ", "))
    }
}

if ($Command.Count -gt 0) {
    & $Command[0] @($Command[1..($Command.Count - 1)])
}
