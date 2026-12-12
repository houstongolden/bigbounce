#!/bin/sh
# Run from a checkout with the two supplied paper modules present.
set -eu
cd "$(dirname "$0")"
python="${PYTHON:-python3}"
"$python" -B action.py
"$python" -B certify.py
"$python" -B compare.py
"$python" -B figure.py
