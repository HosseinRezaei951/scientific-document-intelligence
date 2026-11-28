#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
export MINERU_HOME="$ROOT_DIR"

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/ and rerun this script." >&2
  exit 1
fi


uv python install 3.12
if [[ ! -x .venv/bin/python ]]; then
  uv venv --python 3.12 .venv
else
  VENV_PYTHON_VERSION="$(.venv/bin/python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
  if [[ "$VENV_PYTHON_VERSION" != "3.12" ]]; then
    echo "Existing .venv uses Python $VENV_PYTHON_VERSION; this project requires Python 3.12. Remove .venv and rerun setup." >&2
    exit 1
  fi
fi

uv pip install --python .venv/bin/python 'mineru==4.2.3' 'httpx[socks]==0.28.1' 'requests[socks]==2.34.2' 'PyYAML==6.0.4' 'pypdf==7.1.1'

.venv/bin/python scripts/apply_mineru_compat.py

mkdir -p config input/pdfs output logs temp models
./scripts/download_models.sh
./scripts/check_gpu.sh
.venv/bin/mineru version --json

echo "Setup complete. Activate with: source .venv/bin/activate"
