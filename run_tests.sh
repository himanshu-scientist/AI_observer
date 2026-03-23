#!/usr/bin/env bash
set -euo pipefail

VENV_PATH="$(pwd)/.venv"

if [ ! -d "$VENV_PATH" ]; then
  python3 -m venv "$VENV_PATH"
fi

PYTHON="$VENV_PATH/bin/python"
PIP="$VENV_PATH/bin/pip"

$PIP install -r requirements.txt
$PYTHON -m pytest -q
