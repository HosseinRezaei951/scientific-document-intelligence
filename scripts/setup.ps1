$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $Root
$env:MINERU_HOME = $Root
$env:MINERU_CONFIG = Join-Path $Root 'config/mineru.yaml'

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Error 'uv is required. Install it from https://docs.astral.sh/uv/ and rerun this script.'
}

uv python install 3.12
if ($LASTEXITCODE -ne 0) { throw 'uv could not install Python 3.12.' }
$Python = Join-Path $Root '.venv/Scripts/python.exe'
if (-not (Test-Path $Python)) {
    uv venv --python 3.12 .venv
    if ($LASTEXITCODE -ne 0) { throw 'uv could not create the virtual environment.' }
} else {
    $VenvPythonVersion = & $Python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")'
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the existing virtual environment Python version.' }
    if ($VenvPythonVersion -ne '3.12') { throw "Existing .venv uses Python $VenvPythonVersion; this project requires Python 3.12. Remove .venv and rerun setup." }
}
uv pip install --python $Python 'mineru==4.2.3' 'httpx[socks]==0.28.1' 'requests[socks]==2.34.2' 'PyYAML==6.0.4' 'pypdf==7.1.1'
if ($LASTEXITCODE -ne 0) { throw 'uv could not install project dependencies.' }
& $Python scripts/apply_mineru_compat.py
if ($LASTEXITCODE -ne 0) { throw 'MinerU compatibility patch failed.' }
New-Item -ItemType Directory -Force -Path config,input/pdfs,output,logs,temp,models | Out-Null
& (Join-Path $Root 'scripts/download_models.ps1')
& (Join-Path $Root 'scripts/check_gpu.ps1')
& (Join-Path $Root '.venv/Scripts/mineru-kit.exe') version --json
if ($LASTEXITCODE -ne 0) { throw 'MinerU version check failed.' }
Write-Host 'Setup complete. Activate with: .\.venv\Scripts\Activate.ps1'
