$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location -LiteralPath $repoRoot
$reportDirectory = Join-Path $repoRoot 'reports/deployment'
New-Item -ItemType Directory -Force -Path $reportDirectory | Out-Null
$environmentFile = Join-Path $repoRoot '.env.c-evidence'
if (-not (Test-Path -LiteralPath $environmentFile)) {
    $values = @{
        MYSQL_DATABASE = 'carbon_campus'
        MYSQL_USER = 'carbon_app'
        MYSQL_PASSWORD = [guid]::NewGuid().ToString('N')
        MYSQL_ROOT_PASSWORD = [guid]::NewGuid().ToString('N')
        SECRET_KEY = ([guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N'))
        GRAFANA_PASSWORD = [guid]::NewGuid().ToString('N')
        HTTP_PORT = '18080'
        PROMETHEUS_PORT = '19090'
        GRAFANA_PORT = '13000'
    }
    $values.GetEnumerator() | ForEach-Object { '{0}={1}' -f $_.Key, $_.Value } |
        Set-Content -LiteralPath $environmentFile -Encoding ascii
}
$composeArguments = @('compose', '--project-name', 'carbon-campus-c-evidence', '--env-file', $environmentFile, '-f', 'compose.yaml', '--profile', 'observability')
$transcriptPath = Join-Path $reportDirectory ('startup-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.txt')
Start-Transcript -Path $transcriptPath -Force
try {
    Write-Host ('Started at {0}' -f (Get-Date -Format o))
    $gitCommand = Get-Command git -ErrorAction SilentlyContinue
    if ($gitCommand) {
        & $gitCommand.Source rev-parse HEAD
        if ($LASTEXITCODE -ne 0) { Write-Warning 'Git could not resolve HEAD. Startup will continue.' }
    } else {
        Write-Warning 'Git is not on PATH. Commit metadata was not collected; startup will continue.'
    }
    $dockerCommand = Get-Command docker -ErrorAction SilentlyContinue
    $dockerExecutable = if ($dockerCommand) { $dockerCommand.Source } else { 'C:/Program Files/Docker/Docker/resources/bin/docker.exe' }
    if (-not (Test-Path -LiteralPath $dockerExecutable)) { throw 'Docker executable was not found.' }
    & $dockerExecutable version
    if ($LASTEXITCODE -ne 0) { throw 'Docker engine is unavailable.' }
    $diagnosticStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    & $dockerExecutable @composeArguments logs --no-color --tail 300 backend mysql 2>&1 |
        Out-File -LiteralPath (Join-Path $reportDirectory ('before-rebuild-' + $diagnosticStamp + '.txt')) -Encoding utf8
    & $dockerExecutable @composeArguments up --build -d --wait --wait-timeout 240
    if ($LASTEXITCODE -ne 0) {
        & $dockerExecutable @composeArguments logs --no-color --tail 100
        throw ('Compose startup failed. See ' + $transcriptPath)
    }
    & $dockerExecutable @composeArguments ps
    if ($LASTEXITCODE -ne 0) { throw 'Could not read Compose status.' }
    foreach ($endpoint in @('healthz', 'metrics')) {
        $response = Invoke-WebRequest -Uri ('http://localhost:18080/' + $endpoint) -UseBasicParsing
        $responseText = if ($response.Content -is [byte[]]) { [System.Text.Encoding]::UTF8.GetString($response.Content) } else { [string]$response.Content }
        $responseText | Set-Content -LiteralPath (Join-Path $reportDirectory ($endpoint + '.txt')) -Encoding utf8
        if ($endpoint -eq 'healthz') {
            $healthResult = $responseText | ConvertFrom-Json
            if ($healthResult.status -ne 'ok') { throw 'Backend readiness response did not report status=ok.' }
        }
        if ($endpoint -eq 'metrics' -and $responseText -notmatch '(?m)^http_requests_total') {
            throw 'The metrics endpoint did not return backend request metrics.'
        }
        Write-Host ($endpoint + ' HTTP ' + $response.StatusCode)
    }
    Write-Host 'API http://localhost:18080/healthz'
    Write-Host 'Prometheus http://localhost:19090'
    Write-Host 'Grafana http://localhost:13000'
    Write-Host 'The current frontend is a placeholder. Real Vue UI acceptance is still pending.'
    Write-Host 'Startup evidence saved. Performance and recovery drills have not run.'
} finally {
    Stop-Transcript
}
