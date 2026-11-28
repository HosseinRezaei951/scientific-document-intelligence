$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$env:MINERU_HOME = $Root
$env:MINERU_CONFIG = Join-Path $Root 'config/mineru.yaml'
$MinerU = Join-Path $Root '.venv/Scripts/mineru-kit.exe'
if (-not (Test-Path $MinerU)) { throw 'MinerU is not installed. Run .\scripts\setup.ps1 first.' }
& $MinerU hardware info --json
if ($LASTEXITCODE -ne 0) { throw 'MinerU hardware info failed.' }
& $MinerU hardware detect --json
if ($LASTEXITCODE -ne 0) { throw 'MinerU hardware detection failed.' }
