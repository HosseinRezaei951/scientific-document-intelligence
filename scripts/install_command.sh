#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="${HOME}/.local/bin"
COMMAND_PATH="${BIN_DIR}/mineru"
RUNNER="${ROOT_DIR}/scripts/run.sh"

mkdir -p "$BIN_DIR"
if [[ -e "$COMMAND_PATH" || -L "$COMMAND_PATH" ]]; then
  if [[ -L "$COMMAND_PATH" && "$(readlink "$COMMAND_PATH")" == "$RUNNER" ]]; then
    echo "The global mineru command is already installed: $COMMAND_PATH"
    exit 0
  fi
  echo "Cannot install: $COMMAND_PATH already exists and is not this project's runner." >&2
  echo "Move that file manually if you want to replace it." >&2
  exit 1
fi

ln -s "$RUNNER" "$COMMAND_PATH"
echo "Installed: $COMMAND_PATH -> $RUNNER"
case ":${PATH}:" in
  *":${BIN_DIR}:"*) ;;
  *) echo "Add this to your shell profile to use 'mineru' everywhere: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac
