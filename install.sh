#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/cedar"
BIN_LINK="${HOME}/.local/bin/cedar"

if [[ "${1:-}" == "--uninstall" ]]; then
  rm -f "$BIN_LINK"
  rm -rf "$INSTALL_DIR"
  echo "已卸载 cedar（移除 $BIN_LINK 与 $INSTALL_DIR）。"
  exit 0
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "错误：未找到 python3，请先安装 Python 3.10 或更高版本。" >&2
  exit 1
fi

if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
  echo "错误：需要 Python 3.10 或更高版本（当前：$(python3 -V 2>&1)）。" >&2
  exit 1
fi

SRC_FILE="${SCRIPT_DIR}/src/cedar.py"
if [[ ! -f "$SRC_FILE" ]]; then
  SRC_FILE="${SCRIPT_DIR}/bin/cedar"
fi
if [[ ! -f "$SRC_FILE" ]]; then
  echo "错误：未找到 cedar 可执行文件或源代码。" >&2
  exit 1
fi

mkdir -p "$INSTALL_DIR" "${HOME}/.local/bin"
cp "$SRC_FILE" "${INSTALL_DIR}/cedar.py"
chmod +x "${INSTALL_DIR}/cedar.py"
ln -sf "${INSTALL_DIR}/cedar.py" "$BIN_LINK"

echo "安装完成！"
echo "  程序文件：${INSTALL_DIR}/cedar.py"
echo "  命令入口：${BIN_LINK}"
if [[ ":${PATH}:" != *":${HOME}/.local/bin:"* ]]; then
  echo "提示：${HOME}/.local/bin 不在当前 PATH 中，请在 ~/.bashrc 或 ~/.zshrc 中添加："
  echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
fi
echo "现在可直接运行：cedar（屏保模式：cedar -s --clock）"
