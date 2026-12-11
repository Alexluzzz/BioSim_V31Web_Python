#!/bin/sh
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  exec python3 app.py --port 0
fi
echo 'Se requiere Python 3.10 o superior.'
exit 1
