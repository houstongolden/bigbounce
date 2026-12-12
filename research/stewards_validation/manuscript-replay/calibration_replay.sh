#!/bin/bash
set -euo pipefail
out=${1:?supply fresh directory}
mkdir "$out"
export OPENBLAS_NUM_THREADS=1
path0=papers/axial-constraint-transfer
git -C "$(git rev-parse --show-toplevel)" archive 7a283bbc921a310ec049198cfea70a91931e6537 "$path0/code" "$path0/data" | tar -x -C "$out"
python -B -W error calibration_replay.py "$out/$path0/code"
