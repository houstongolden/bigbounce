#!/bin/bash
set -euo pipefail
if [[ $# -ne 6 ]]; then
  printf '%s\n' 'Usage: bash execute.sh PAINTER_SOURCE CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR ARCHIVED_SOUTH_JSON' >&2
  exit 2
fi
lane="$(cd "$(dirname "$0")" && pwd)"
source_dir=$(cd "$1" && pwd)
catalog=$(cd "$2" && pwd)
manifest=$(cd "$(dirname "$3")" && pwd)/$(basename "$3")
python=$(cd "$4" && pwd)/bin/python
mpi=$(cd "$5" && pwd)
south_design=$(cd "$(dirname "$6")" && pwd)/$(basename "$6")
north_design="$lane/../desi-radial-ngc-transfer/result.json"
cd "$lane"
shasum -a 256 -c processing-preflight.sha256
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$source_dir:$source_dir/radial:$source_dir/native"
export MPI4PY_LIBMPI="$mpi/libmpi.dylib" DYLD_LIBRARY_PATH="$mpi"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for cap in NGC SGC; do
  if [[ -e "result-$cap.json" ]]; then
    printf 'Existing %s output retained. Verify the freeze and result before replay.\n' "$cap" >&2
    exit 1
  fi
  args=("$python" fresh.py "$cap" "$catalog" "$manifest" "$source_dir/meshes.json" "$source_dir/radial" \
    "$source_dir/pilot-result.json" "$source_dir/design-result.json" "$north_design" "$south_design" design.json "result-$cap.json")
  if [[ "$cap" == SGC ]]; then args+=(--other result-NGC.json); fi
  /usr/bin/time -l "${args[@]}"
done
