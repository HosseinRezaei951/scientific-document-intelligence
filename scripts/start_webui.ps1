$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $Root
$env:MINERU_HOME = $Root
$env:MINERU_CONFIG = Join-Path $Root 'config/mineru.yaml'
$MinerU = Join-Path $Root '.venv/Scripts/mineru-kit.exe'
if (-not (Test-Path $MinerU)) { throw 'MinerU is not installed. Run .\scripts\setup.ps1 first.' }
$Tier = if ($env:MINERU_WEBUI_TIER) { $env:MINERU_WEBUI_TIER } else { 'standard' }
& $MinerU models verify --tier $Tier --small-backend onnx --vlm-engine llama-cpp
if ($LASTEXITCODE -ne 0) { throw 'Required models are not verified.' }
$HostAddress = if ($env:MINERU_WEBUI_HOST) { $env:MINERU_WEBUI_HOST } else { '127.0.0.1' }
$Port = if ($env:MINERU_WEBUI_PORT) { $env:MINERU_WEBUI_PORT } else { '7860' }
& $MinerU webui --server-name $HostAddress --server-port $Port --output-dir (Join-Path $Root 'output') --tier $Tier --api-server-concurrency 1 --api-server-preload-models
exit $LASTEXITCODE
