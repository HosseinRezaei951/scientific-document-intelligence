param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$MinerUArgs
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$env:MINERU_HOME = $Root
$env:MINERU_CONFIG = Join-Path $Root 'config/mineru.yaml'
$Python = Join-Path $Root '.venv/Scripts/python.exe'
if (-not (Test-Path $Python)) { throw 'Python environment is missing. Run .\scripts\setup.ps1 first.' }
& $Python (Join-Path $Root 'scripts/process_pdfs.py') @MinerUArgs
exit $LASTEXITCODE
