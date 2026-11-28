$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Python = Join-Path $Root '.venv/Scripts/python.exe'
if (-not (Test-Path $Python)) { throw 'Python environment is missing. Run .\scripts\setup.ps1 first.' }
& $Python -m unittest discover -s (Join-Path $Root 'tests') -v
exit $LASTEXITCODE
