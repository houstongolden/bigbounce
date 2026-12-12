#!/bin/sh
# Usage: sh replay_table.sh NEW_DIRECTORY
# Run from the supplement with the pinned environment available.
set -eu
test "$#" = 1 || { echo "Supply a new output directory" >&2; exit 2; }
src=$(CDPATH= cd "$(dirname "$0")" && pwd)
mkdir "$1"
cd "$1"
cp "$src"/*.py "$src/MANUSCRIPT.md" "$src/requirements.txt" .
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$PWD/mpl"
python="${PYTHON:-python3}"
"$python" -u certify.py > certificate.txt
"$python" -u proper_band.py > proper-band-output.txt
"$python" -u crossed.py > crossed-output.txt
"$python" compare_table.py
"$python" test_table.py
"$python" proper_plot.py
"$python" crossed_check.py > crossed-check.txt
for f in certificate.txt proper-band-output.txt crossed-output.txt proper-band.csv proper-band.png crossed-check.txt; do
    cmp "$f" "$src/$f"
    echo "Matched $f"
done
