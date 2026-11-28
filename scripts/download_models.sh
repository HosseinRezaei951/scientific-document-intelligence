#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export MINERU_HOME="$ROOT_DIR"

if [[ ! -x .venv/bin/mineru-kit ]]; then
  echo 'MinerU is not installed; run ./scripts/setup.sh first.' >&2
  exit 1
fi


export MINERU_CONFIG="$ROOT_DIR/config/mineru.yaml"
export HF_HUB_DISABLE_XET=1
.venv/bin/mineru-kit models download --tier standard --small-backend onnx --vlm-engine llama-cpp --source auto --verbose
.venv/bin/mineru-kit models verify --tier standard --small-backend onnx --vlm-engine llama-cpp
