#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMP_DIR="$ROOT_DIR/temp"
if [[ ! -d "$TEMP_DIR" || "$TEMP_DIR" == / || "$TEMP_DIR" == "$ROOT_DIR" ]]; then
  echo "Refusing to clean an invalid temp directory: $TEMP_DIR" >&2
  exit 1
fi
shopt -s dotglob nullglob
for path in "$TEMP_DIR"/*; do
  [[ -e "$path" || -L "$path" ]] && rm -rf -- "$path"
done
shopt -u dotglob nullglob
echo "Temporary files removed from $TEMP_DIR"
