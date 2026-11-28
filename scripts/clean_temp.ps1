$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$TempDir = Join-Path $Root 'temp'
if (-not (Test-Path $TempDir) -or $TempDir -eq $Root) { throw "Refusing to clean invalid temporary directory: $TempDir" }
Get-ChildItem -LiteralPath $TempDir -Force | Remove-Item -Recurse -Force
Write-Host "Temporary files removed from $TempDir"
