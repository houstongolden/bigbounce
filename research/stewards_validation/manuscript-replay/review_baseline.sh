#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir baseline
run_case(){
    python -B "$1/packet/code/$2.py" > "baseline/$3.json"
    cmp "baseline/$3.json" "$1/packet/data/$3.json"
    echo "PASS $3"
}
run_case axial regular_axial replay
run_case axial axial_dhost screen_replay
run_case cubic tensor_state_transport transport-replay
