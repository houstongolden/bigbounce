#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir shear-run
python -B -W error axial/axial_calibration.py > shear-run/axial-calibration.txt
python -B -W error axial/calibration_replay.py "$PWD/axial/packet/code" > shear-run/calibration-replay.txt
python -B -W error axial/shear_limit.py > shear-run/shear-limit.txt
for file in axial-calibration calibration-replay shear-limit; do
    cmp "shear-run/$file.txt" "axial/$file.txt"
    echo "PASS $file"
done
