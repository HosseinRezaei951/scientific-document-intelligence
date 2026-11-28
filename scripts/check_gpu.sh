#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export MINERU_HOME="$ROOT_DIR"
export MINERU_CONFIG="$ROOT_DIR/config/mineru.yaml"

if [[ ! -x .venv/bin/mineru-kit ]]; then
  echo 'MinerU is not installed; run ./scripts/setup.sh first.' >&2
  exit 1
fi

.venv/bin/mineru-kit hardware info --json
.venv/bin/mineru-kit hardware detect --json
