#!/bin/bash
set -euo pipefail
if [[ $# -ne 6 ]]; then
  printf '%s\n' 'Usage: bash replay.sh SOURCE_GIT CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR OUTPUT_DIR' >&2
  exit 2
fi
repo=$(cd "$1" && pwd)
catalog=$(cd "$2" && pwd)
manifest=$(cd "$(dirname "$3")" && pwd)/$(basename "$3")
venv=$(cd "$4" && pwd)
mpi=$(cd "$5" && pwd)
output=$(cd "$6" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
workspace=$(mktemp -d "$output/desi-budget-replay.XXXXXX")
bundle="$workspace/painter"
lane="$workspace/frozen"
native=8f3321b5681581c2b9605762b5b3e25485d751a7
parent=177ff7173168066fa7179f9f1d6ba3eb289d1adc
pilot=c379c411194e6544b091c0e01150f85eb35a3690
design=cbe6f283769dc326fc9fc3c1e3a07ef608bc6c5c
north=32aa3838ddaf7bcce1ec929285ff57698a054096
south=41a56e7d3ec52c41fd1917a7968db55c65143ef2
source=research/stewards_validation/desi
design_path=research/desi-radial-allocation-20261206
mkdir -p "$bundle/"{fit-dev,native,manifest-estimator,radial} "$lane" "$workspace/desi-radial-ngc-transfer"
git -C "$repo" archive "$native:$source/cross-tracer-intake" | tar -xf - -C "$bundle/native"
git -C "$repo" show "$native:$source/fit-dev/catalog_reduction.py" > "$bundle/fit-dev/catalog_reduction.py"
git -C "$repo" show "$native:$source/manifest-estimator/mock1.manifest.json" > "$bundle/manifest-estimator/mock1.manifest.json"
git -C "$repo" show "$parent:research/desi-placement-mesh-20261206/meshes.json" > "$bundle/meshes.json"
git -C "$repo" archive "$parent:research/desi-external-radial-20261206" | tar -xf - -C "$bundle/radial"
(cd "$bundle/radial/dr1-v1.5" && shasum -a 256 -c densities.sha256)
git -C "$repo" show "$pilot:research/desi-crossed-radial-seeds-20261206/result.json" > "$bundle/pilot-result.json"
git -C "$repo" show "$design:$design_path/allocation.py" > "$bundle/allocation.py"
git -C "$repo" show "$design:$design_path/result.json" > "$bundle/design-result.json"
git -C "$repo" show "$north:research/desi-radial-ngc-transfer-20261206/result.json" > "$workspace/desi-radial-ngc-transfer/result.json"
git -C "$repo" show "$south:research/desi-radial-minimax-20261206/result.json" > "$workspace/south-design.json"
cp "$here"/{PROTOCOL.md,design.py,design.json,fresh.py,execute.sh,processing-preflight.sha256,reduction.py} "$lane/"
"$venv/bin/python" "$lane/design.py" "$workspace/desi-radial-ngc-transfer/result.json" "$workspace/south-design.json" > "$workspace/design-replay.json"
cmp "$lane/design.json" "$workspace/design-replay.json"
bash "$lane/execute.sh" "$bundle" "$catalog" "$manifest" "$venv" "$mpi" "$workspace/south-design.json"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$venv/bin/python" "$lane/reduction.py" "$lane/result-NGC.json" "$lane/result-SGC.json" "$lane/design.json" > "$lane/summary.json"
printf 'Replay artifacts: %s\n' "$lane"
