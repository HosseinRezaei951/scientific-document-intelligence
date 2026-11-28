$ErrorActionPreference = 'Continue'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $Root
$env:MINERU_HOME = $Root
$env:MINERU_CONFIG = Join-Path $Root 'config/mineru.yaml'
Write-Host '--- Operating system ---'
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber
Write-Host '--- CPU and memory ---'
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory
Write-Host '--- Disk ---'
Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free
Write-Host '--- NVIDIA ---'
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { nvidia-smi } else { Write-Host 'nvidia-smi not found' }
Write-Host '--- MinerU ---'
$MinerU = Join-Path $Root '.venv/Scripts/mineru-kit.exe'
if (Test-Path $MinerU) { & $MinerU version --json } else { Write-Host 'Environment is not installed; run .\scripts\setup.ps1' }
