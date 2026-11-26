$ErrorActionPreference = 'Stop'
$previousEncoding = [Console]::OutputEncoding
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
Push-Location $PSScriptRoot
$log = [System.Collections.Generic.List[string]]::new()
$log.Add('# Docker evidence')
$log.Add('')
$log.Add("Run at $(Get-Date -Format o)")
$fence = '~~~'

function Invoke-DockerStep {
    param([string[]]$Arguments, [switch]$AllowFailure)

    $log.Add('')
    $log.Add('## docker ' + ($Arguments -join ' '))
    $log.Add('')
    $log.Add($fence + 'text')
    $ErrorActionPreference = 'Continue'
    $PSNativeCommandUseErrorActionPreference = $false
    & docker @Arguments 2>&1 | ForEach-Object {
        $line = "$_"
        $log.Add($line)
        Write-Host $line
    }
    $status = $LASTEXITCODE
    $log.Add($fence)
    $log.Add('')
    $log.Add("Exit code: $status")
    if ($status -ne 0 -and -not $AllowFailure) {
        throw "Docker step failed with exit code $status"
    }
}

try {
    Invoke-DockerStep -Arguments @('compose', 'up', '-d', '--build', '--wait', '--wait-timeout', '180')
    Invoke-DockerStep -Arguments @('compose', 'ps', '-a')
    Invoke-DockerStep -Arguments @('ps', '--filter', 'label=com.docker.compose.project=p2-stream-v2')
    Invoke-DockerStep -Arguments @('compose', 'port', 'api', '8080')
    Invoke-DockerStep -Arguments @('compose', 'exec', '-T', 'api', 'python', 'telemetry.py', 'demo')
    $log.Add('')
    $log.Add('Result: Compose and streaming/batch scenario passed.')
}
catch {
    $log.Add('')
    $log.Add('Result: verification stopped with an error.')
    $log.Add($_.Exception.Message)
    Invoke-DockerStep -Arguments @('compose', 'ps', '-a') -AllowFailure
    Invoke-DockerStep -Arguments @('compose', 'logs', '--no-color', '--tail=30') -AllowFailure
    throw
}
finally {
    try {
        $log | Set-Content -Encoding utf8 -LiteralPath 'docker-evidence.md'
        Write-Host 'Saved docker-evidence.md'
    }
    finally {
        Pop-Location
        [Console]::OutputEncoding = $previousEncoding
    }
}
