#!/bin/bash
set -euo pipefail
if [ "$#" -lt 5 ] || [ "$#" -gt 6 ]; then
  echo 'Usage: bash replay.sh BIGBOUNCE_CHECKOUT ESTIMATOR_EXHIBIT STEWARDS_CHECKOUT VERIFIED_MOCK1 OUTPUT_DIR [PYTHON]' >&2
  exit 2
fi

packet="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bigbounce="$(cd "$1" && pwd)"
exhibit="$(cd "$2" && pwd)"
stewards="$(cd "$3" && pwd)/research/stewards_validation/desi"
catalogue="$(cd "$4" && pwd)"
mkdir -p "$5"
out="$(cd "$5" && pwd)"
python="${6:-python3}"
for name in mesh96.json mesh128.json mesh-comparison.json replay-verification.json; do
  if [ -e "$out/$name" ] || [ -L "$out/$name" ]; then
    echo "Output already exists: $out/$name" >&2
    exit 1
  fi
done

export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH="$exhibit:$bigbounce/research/desi_tagged_mesh_20261205/precision:$bigbounce/research/desi_tagged_lattice_20261205:$stewards/cross-tracer-intake:$stewards/fit-dev"
"$python" - "$packet/dependencies.json" "$exhibit" "$bigbounce" "$stewards" "$catalogue" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

manifest, exhibit, bigbounce, stewards, catalogue = map(Path, sys.argv[1:])
entries = json.loads(manifest.read_text())
for key, root in [('exhibit', exhibit), ('bigbounce', bigbounce), ('stewards', stewards)]:
    for name, expected in entries[key].items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != expected:
            raise SystemExit(f'Pinned dependency differs: {key}/{name}')
for sidecar in ('mock1-lrg-official.json', 'lrg-qso-native-results.json'):
    expected = entries['stewards']['cross-tracer-intake/'+sidecar]
    if hashlib.sha256((catalogue/sidecar).read_bytes()).hexdigest() != expected:
        raise SystemExit(f'Mock-1 intake sidecar differs: {sidecar}')
print('Pinned estimator and intake dependencies verified')
PY

for mesh in 96 128; do
  "$python" "$packet/shell_average.py" "$catalogue" "$exhibit/dense-results.json" "$out/mesh$mesh.json" --mesh "$mesh"
done
"$python" "$packet/compare_meshes.py" "$out/mesh96.json" "$out/mesh128.json" > "$out/mesh-comparison.json"
"$python" "$packet/verify_replay.py" "$out" | tee "$out/replay-verification.json"
