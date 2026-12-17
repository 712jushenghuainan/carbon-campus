param(
    [Parameter(Mandatory = $true)][string]$BackupFile,
    [switch]$ConfirmRestore,
    [string]$EnvFile = ".env",
    [string]$ProjectName = ""
)

$ErrorActionPreference = "Stop"
if (-not $ConfirmRestore) {
    throw "Restore replaces data in the configured database. Re-run with -ConfirmRestore after verifying the target and backup."
}
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repoRoot
$composeArguments = @("compose", "--env-file", $EnvFile, "-f", "compose.yaml")
if ($ProjectName) { $composeArguments += @("--project-name", $ProjectName) }
$resolvedBackup = (Resolve-Path -LiteralPath $BackupFile).Path
if ((Get-Item -LiteralPath $resolvedBackup).Length -eq 0) {
    throw "Backup file is empty: $resolvedBackup"
}

Get-Content -LiteralPath $resolvedBackup -Raw -Encoding UTF8 | & docker @composeArguments exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot "$MYSQL_DATABASE"'
if ($LASTEXITCODE -ne 0) {
    throw "mysql restore failed with exit code $LASTEXITCODE"
}
Write-Host "Restore completed from $resolvedBackup"
