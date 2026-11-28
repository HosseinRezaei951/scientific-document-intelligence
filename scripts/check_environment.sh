#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export MINERU_HOME="$ROOT_DIR"
export MINERU_CONFIG="$ROOT_DIR/config/mineru.yaml"

printf '%s\n' '--- Operating system ---'
if [[ "$(uname -s)" == Darwin ]]; then
  sw_vers
  uname -r
else
  if [[ -f /etc/os-release ]]; then . /etc/os-release; printf '%s\n' "${PRETTY_NAME:-unknown}"; fi
  uname -r
fi
printf '%s\n' '--- CPU and memory ---'
if [[ "$(uname -s)" == Darwin ]]; then
  sysctl -n machdep.cpu.brand_string
  sysctl -n hw.logicalcpu
  sysctl -n hw.memsize | awk '{printf "Memory: %.1f GiB\\n", $1/1024/1024/1024}'
else
  if command -v lscpu >/dev/null 2>&1; then
    lscpu | grep -E 'Model name|CPU\(s\)|Core\(s\) per socket' | head -n 4
  else
    printf 'Logical CPUs: %s\n' "$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo unknown)"
    grep -m 1 'model name' /proc/cpuinfo 2>/dev/null || true
  fi
  if command -v free >/dev/null 2>&1; then
    free -h
  elif [[ -r /proc/meminfo ]]; then
    grep -E 'MemTotal|MemAvailable' /proc/meminfo
  else
    echo 'Memory information unavailable'
  fi
fi
printf '%s\n' '--- Disk ---'
df -h "$ROOT_DIR"
printf '%s\n' '--- NVIDIA ---'
if command -v nvidia-smi >/dev/null 2>&1; then nvidia-smi; else echo 'nvidia-smi not found (expected on systems without NVIDIA GPUs)'; fi
printf '%s\n' '--- MinerU ---'
if [[ -x .venv/bin/mineru-kit ]]; then .venv/bin/mineru-kit version --json; else echo 'Environment is not installed; run ./scripts/setup.sh'; fi
