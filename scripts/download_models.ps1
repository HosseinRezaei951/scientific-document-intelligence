$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $Root
$env:MINERU_HOME = $Root
$env:MINERU_CONFIG = Join-Path $Root 'config/mineru.yaml'
$env:HF_HUB_DISABLE_XET = '1'
$MinerU = Join-Path $Root '.venv/Scripts/mineru-kit.exe'
if (-not (Test-Path $MinerU)) { throw 'MinerU is not installed. Run .\scripts\setup.ps1 first.' }
& $MinerU models download --tier standard --small-backend onnx --vlm-engine llama-cpp --source auto --verbose
if ($LASTEXITCODE -ne 0) { throw 'Model download failed.' }
& $MinerU models verify --tier standard --small-backend onnx --vlm-engine llama-cpp
if ($LASTEXITCODE -ne 0) { throw 'Model verification failed.' }
