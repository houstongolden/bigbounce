#!/bin/bash
set -euo pipefail
if [[ $# -ne 5 ]]; then
  printf 'Usage: bash replay.sh SOURCE_GIT CATALOG_DIR LRG_MANIFEST MPI_VENV MPI_LIBRARY_DIR\n' >&2
  exit 2
fi
repo=$(cd "$1" && pwd)
packet=$(cd "$(dirname "$0")" && pwd)
archive=$(mktemp -d "$packet/replay.XXXXXX")
mkdir "$archive/desi-radial-minimax" "$archive/north"
south=41a56e7d3ec52c41fd1917a7968db55c65143ef2
git -C "$repo" show "$south:research/desi-radial-minimax-20261206/result.json" > "$archive/desi-radial-minimax/result.json"
cp "$packet/"{fresh.py,run.sh} "$archive/north/"
bash "$archive/north/run.sh" "$repo" "$2" "$3" "$4" "$5" "$archive/north/result.json"
for inputs in "$archive/north/"result.inputs.*; do
  "$4/bin/python" "$packet/compare.py" "$archive/north/result.json" "$archive/desi-radial-minimax/result.json" \
    "$inputs/pilot-result.json" "$inputs/design-result.json" "$inputs/radial/result.json" "$archive/summary.json"
done
printf 'Replay packet at %s\n' "$archive"
