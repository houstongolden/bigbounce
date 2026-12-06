#!/bin/bash
set -euo pipefail
lab="$HOME/Code/science-stewards"
source_dir="$HOME/Code/bigbounce-wt-stewards-validation/research/stewards_validation/desi"
catalog="$lab/desi-custody-audit/released-lrg-mock1"
setup="$lab/desi-latitude/fit-dev"
cd "$setup"
source ./build-env.sh
cd "$lab/desi-mesh-resolution/precision-confirmation"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$source_dir/cross-tracer-intake:$source_dir/fit-dev:$lab/desi-tagged-lattice"
/usr/bin/time -p "$setup/.venv/bin/python" compare_resolution.py "$catalog" "$catalog/mock1-lrg-official.json" "$catalog/lrg-qso-native-results.json" "$lab/desi-tagged-mesh/sgc-confirmation.json" "$1"
