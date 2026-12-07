#!/bin/bash
set -euo pipefail
if [[ $# -ne 6 ]]; then
  printf 'Usage: bash run.sh SOURCE_GIT CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR OUTPUT_JSON\n' >&2
  exit 2
fi
repo=$(cd "$1" && pwd)
input=$(cd "$2" && pwd)
manifest=$(cd "$(dirname "$3")" && pwd)/$(basename "$3")
python=$(cd "$4" && pwd)/bin/python
mpi=$(cd "$5" && pwd)
output=$(cd "$(dirname "$6")" && pwd)/$(basename "$6")
lane=$(cd "$(dirname "$0")" && pwd)
native=8f3321b5681581c2b9605762b5b3e25485d751a7
parent=177ff7173168066fa7179f9f1d6ba3eb289d1adc
allocation_parent=c379c411194e6544b091c0e01150f85eb35a3690
design=cbe6f283769dc326fc9fc3c1e3a07ef608bc6c5c
design_path=research/desi-radial-allocation-20261206
source=research/stewards_validation/desi
scratch=$(mktemp -d "${output%.json}.inputs.XXXXXX")
mkdir "$scratch/"{fit-dev,native,manifest-estimator,radial}
git -C "$repo" archive "$native:$source/cross-tracer-intake" | tar -xf - -C "$scratch/native"
git -C "$repo" show "$native:$source/fit-dev/catalog_reduction.py" > "$scratch/fit-dev/catalog_reduction.py"
git -C "$repo" show "$native:$source/manifest-estimator/mock1.manifest.json" > "$scratch/manifest-estimator/mock1.manifest.json"
git -C "$repo" show "$parent:research/desi-placement-mesh-20261206/meshes.json" > "$scratch/meshes.json"
git -C "$repo" archive "$parent:research/desi-external-radial-20261206" | tar -xf - -C "$scratch/radial"
(cd "$scratch/radial/dr1-v1.5" && shasum -a 256 -c densities.sha256)
git -C "$repo" show "$allocation_parent:research/desi-crossed-radial-seeds-20261206/result.json" > "$scratch/pilot-result.json"
git -C "$repo" show "$design:$design_path/allocation.py" > "$scratch/allocation.py"
git -C "$repo" show "$design:$design_path/result.json" > "$scratch/design-result.json"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$scratch:$scratch/radial:$scratch/native" MPI4PY_LIBMPI="$mpi/libmpi.dylib" DYLD_LIBRARY_PATH="$mpi"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$python" "$lane/fresh.py" "$input" "$manifest" "$scratch/meshes.json" "$scratch/radial" "$scratch/pilot-result.json" "$scratch/design-result.json" "$lane/../desi-radial-minimax/result.json" "$output"
