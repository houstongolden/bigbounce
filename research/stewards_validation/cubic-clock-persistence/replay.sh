#!/bin/sh
set -eu
cd "$(dirname "$0")"
python="${PYTHON:-python3}"
paper=../../../papers/cubic-boundary-response
"$python" -B -c 'import sys;sys.exit(int(not __debug__))'
"$python" -B action.py
"$python" -B gauge.py
"$python" -B certify.py field
"$python" -B certify.py kinetic
"$python" -B tests.py
"$python" -B compare.py "$paper/code"
"$python" -B endpoint.py "$paper"
"$python" -B shoot.py
"$python" -B domain.py
