#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export MINERU_HOME="$ROOT_DIR"
export MINERU_CONFIG="$ROOT_DIR/config/mineru.yaml"

if [[ ! -x .venv/bin/mineru-kit ]]; then
  echo "MinerU is not installed. Run ./scripts/setup.sh first." >&2
  exit 1
fi

TIER="${MINERU_WEBUI_TIER:-standard}"
.venv/bin/mineru-kit models verify --tier "$TIER" --small-backend onnx --vlm-engine llama-cpp

HOST="${MINERU_WEBUI_HOST:-127.0.0.1}"
PORT="${MINERU_WEBUI_PORT:-7860}"
exec .venv/bin/mineru-kit webui --server-name "$HOST" --server-port "$PORT" --output-dir "$ROOT_DIR/output" --tier "$TIER" --api-server-concurrency 1 --api-server-preload-models
