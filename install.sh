#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/cedar"
BIN_LINK="${HOME}/.local/bin/cedar"

if [[ "${1:-}" == "--uninstall" ]]; then
  rm -f "$BIN_LINK"
  rm -rf "$INSTALL_DIR"
  echo "Uninstalled cedar (removed $BIN_LINK and $INSTALL_DIR)."
  exit 0
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 not found. Please install Python 3.10 or newer." >&2
  exit 1
fi

if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
  echo "Error: Python 3.10 or newer is required (found: $(python3 -V 2>&1))." >&2
  exit 1
fi

SRC_FILE="${SCRIPT_DIR}/src/cedar.py"
if [[ ! -f "$SRC_FILE" ]]; then
  SRC_FILE="${SCRIPT_DIR}/bin/cedar"
fi
if [[ ! -f "$SRC_FILE" ]]; then
  echo "Error: cedar executable or source not found." >&2
  exit 1
fi

mkdir -p "$INSTALL_DIR" "${HOME}/.local/bin"
cp "$SRC_FILE" "${INSTALL_DIR}/cedar.py"
chmod +x "${INSTALL_DIR}/cedar.py"
ln -sf "${INSTALL_DIR}/cedar.py" "$BIN_LINK"

echo "Installed!"
echo "  Program: ${INSTALL_DIR}/cedar.py"
echo "  Command: ${BIN_LINK}"
if [[ ":${PATH}:" != *":${HOME}/.local/bin:"* ]]; then
  echo "Note: ${HOME}/.local/bin is not in your PATH. Add this to ~/.bashrc or ~/.zshrc:"
  echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
fi
echo "Run now: cedar   (screensaver: cedar -s --clock)"
