#!/bin/bash
# Run from an extracted review kit with an active Python environment.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir run
python -B - <<'PY'
from pathlib import Path
from hashlib import sha256
for line in Path('SHA256SUMS').read_text().splitlines():
    expected,name=line.split('  ',1)
    if sha256(Path(name).read_bytes()).hexdigest()!=expected:
        raise SystemExit("Mismatch in "+name)
print('PASS file hashes')
PY
python -B axial/expansion_readout.py >run/expansion-readout.txt
cmp run/expansion-readout.txt axial/expansion-readout.txt
compile_check(){
    c++ -std=c++17 -O3 "$1" $(pkg-config --cflags --libs mpfr gmp) -o "run/$2"
    "run/$2" >"run/$2.txt"
    cmp "run/$2.txt" "axial/$2.txt"
    echo "PASS $2"
}
compile_check axial/guard.cpp expansion-guard
compile_check axial/mpfr_check.cpp mpfr-output
for test in action_constraints area_clock clock_phase clock_wavelength clock_fold; do
    python -B -W error "cubic/$test.py" "$PWD/cubic/packet/code" >"run/$test.txt"
    echo "Completed $test"
done
cat run/action_constraints.txt run/area_clock.txt | cmp - cubic/action-constraints.txt
cmp run/clock_phase.txt cubic/clock-phase.txt
cmp run/clock_wavelength.txt cubic/clock-wavelength.txt
sed -n '/^proper-time partner/,$p' run/clock_fold.txt | cmp - cubic/clock-fold.txt
echo 'PASS reference logs'
