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
parent=b81fc0929d598bdf65ab22663f2986b02b76471c
source=research/stewards_validation/desi
scratch=$(mktemp -d "${output%.json}.inputs.XXXXXX")
mkdir "$scratch/"{fit-dev,native,manifest-estimator}
git -C "$repo" archive "$native:$source/cross-tracer-intake" | tar -xf - -C "$scratch/native"
git -C "$repo" show "$native:$source/fit-dev/catalog_reduction.py" > "$scratch/fit-dev/catalog_reduction.py"
git -C "$repo" show "$native:$source/manifest-estimator/mock1.manifest.json" > "$scratch/manifest-estimator/mock1.manifest.json"
git -C "$repo" show "$parent:research/desi-placement-mesh-20261206/meshes.json" > "$scratch/meshes.json"
git -C "$repo" show "$parent:research/desi-tracer-attribution-20261206/result.json" > "$scratch/parent.json"
for name in attribution coupling mesh_replay radial_reference; do
  git -C "$repo" show "$parent:research/desi-tracer-attribution-20261206/$name.py" > "$scratch/$name.py"
done
export PYTHONPATH="$scratch:$scratch/native" MPI4PY_LIBMPI="$mpi/libmpi.dylib" DYLD_LIBRARY_PATH="$mpi"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$python" "$lane/tile_attribution.py" "$input" "$manifest" "$scratch/meshes.json" "$scratch/parent.json" "$output"
