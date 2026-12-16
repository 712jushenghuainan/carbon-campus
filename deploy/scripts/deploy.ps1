param(
    [string]$EnvFile = ".env",
    [switch]$Production
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot

if (-not (Test-Path -LiteralPath $EnvFile)) {
    throw "Missing $EnvFile. Copy .env.example to .env and set unique passwords first."
}

$composeArgs = @("--env-file", $EnvFile, "-f", "compose.yaml")
if ($Production) {
    $composeArgs += @("-f", "compose.prod.yaml")
}
$composeArgs += @("up", "--build", "-d")
& docker compose @composeArgs
if ($LASTEXITCODE -ne 0) {
    throw "docker compose failed with exit code $LASTEXITCODE"
}
$httpPort = if ($env:HTTP_PORT) { $env:HTTP_PORT } else { "8080" }
Write-Host "Started. Open http://localhost:$httpPort/"
