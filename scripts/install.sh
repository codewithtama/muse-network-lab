#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
python3 -m pip install -r requirements.txt
if command -v agy >/dev/null 2>&1; then
  agy plugin validate --strict .
  agy plugin install .
else
  echo "Antigravity CLI (agy) not found. Install Antigravity, then run: agy plugin install ."
fi
