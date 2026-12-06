#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -lt 4 ] || [ "$#" -gt 5 ]; then
  echo "Usage: bash replay.sh BIGBOUNCE_MAIN_CHECKOUT STEWARDS_CHECKOUT VERIFIED_MOCK1_DIRECTORY OUTPUT_DIRECTORY [PYTHON]"
  exit 2
fi
packet="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source_repo="$(cd "$1" && pwd)"
stewards_repo="$(cd "$2" && pwd)"
catalogue="$(cd "$3" && pwd)"
mkdir -p "$4"
out="$(cd "$4" && pwd)"
for name in released-pair-wrap-results.json corrected-results.json phase-results.json dense-results.json stochastic-replay.json; do
  if [ -e "$out/$name" ] || [ -L "$out/$name" ]; then
    echo "Output already exists: $out/$name" >&2
    exit 1
  fi
done
python="${5:-python3}"
stewards="$stewards_repo/research/stewards_validation/desi"
precision="$source_repo/research/desi_tagged_mesh_20261205/precision"
lattice="$source_repo/research/desi_tagged_lattice_20261205"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$packet:$precision:$stewards/cross-tracer-intake:$stewards/fit-dev:$lattice"
(cd "$out" && "$python" "$packet/explain_wrap.py" "$catalogue")
"$python" "$packet/test_weighted_interlace.py" "$catalogue" "$out/corrected-results.json"
"$python" "$packet/scan_phases.py" "$catalogue" "$out/corrected-results.json" "$out/phase-results.json"
"$python" "$packet/dense_wave.py" "$catalogue" "$out/dense-results.json"
"$python" "$packet/stochastic.py" "$catalogue" "$out/dense-results.json" "$out/stochastic-replay.json"
