#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export MINERU_HOME="$ROOT_DIR"
export MINERU_CONFIG="$ROOT_DIR/config/mineru.yaml"
exec "$ROOT_DIR/.venv/bin/python" "$ROOT_DIR/scripts/process_pdfs.py" "$@"
