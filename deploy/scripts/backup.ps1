param(
    [string]$OutputDirectory = "deploy/backups",
    [string]$EnvFile = ".env",
    [string]$ProjectName = ""
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot
$OutputDirectory = if ([System.IO.Path]::IsPathRooted($OutputDirectory)) {
    [System.IO.Path]::GetFullPath($OutputDirectory)
} else {
    Join-Path $repoRoot $OutputDirectory
}
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$composeArguments = @("compose", "--env-file", $EnvFile, "-f", "compose.yaml")
if ($ProjectName) { $composeArguments += @("--project-name", $ProjectName) }
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$outputFile = Join-Path $OutputDirectory "carbon-campus-$stamp.sql"

$dump = & docker @composeArguments exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump --single-transaction --routines --triggers -uroot "$MYSQL_DATABASE"'
if ($LASTEXITCODE -ne 0) {
    throw "mysqldump failed with exit code $LASTEXITCODE"
}
[System.IO.File]::WriteAllText($outputFile, ($dump -join [Environment]::NewLine), [System.Text.UTF8Encoding]::new($false))
Write-Host "Backup written to $outputFile"
