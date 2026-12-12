#!/bin/bash
set -euo pipefail
out=${1:?fresh directory required}
mkdir "$out"
code=papers/cubic-boundary-response/code
ref=190a13522684c3ae56db82bf087698e926ee631a
git -C "$(git rev-parse --show-toplevel)" archive "$ref" "$code" "${code%/*}/data" | tar -x -C "$out"
export OPENBLAS_NUM_THREADS=1
python -B -W error clock_epoch.py "$out/$code"
python -B -W error clock_fold.py "$out/$code" > "$out/full-check.txt"
