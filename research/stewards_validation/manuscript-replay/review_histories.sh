#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS >/dev/null
base="$PWD/run/histories"
work="$base/research/stewards_validation/cubic-clock-persistence"
mkdir -p "$base"
mkdir "$base/papers"
mkdir -p "$work"
cp -R cubic/packet "$base/papers/cubic-boundary-response"
cp cubic/contrast/* "$work/"
cd "$work"
unset PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
# Generate new inputs for the sign tests and transfer comparison.
for name in absolute-exit physical-exit physical-cut; do
    mv "$name.txt" "$base/$name.reference"
done
python3 quintic.py refined absolute > absolute-exit.txt
python3 absolute_sign.py
python3 quintic.py refined physical > physical-exit.txt 2> physical-cut.txt || { cat physical-cut.txt >&2; exit 1; }
python3 absolute_sign.py physical
python3 exit_family.py
python3 - "$base" <<'PY'
from pathlib import Path
import sys
import numpy as np

def parse(line):
    words,values=[],[]
    for field in line.split():
        try:
            values.append(float(field))
        except ValueError:
            words.append(field)
    assert np.isfinite(values).all()
    return words,values

for name,n in [('absolute-exit',8),('physical-exit',8),('physical-cut',4)]:
    actual=Path(name+'.txt').read_text().splitlines()
    expected=(Path(sys.argv[1])/(name+'.reference')).read_text().splitlines()
    assert len(actual)==len(expected)==n
    for line,ref in zip(actual,expected,strict=True):
        keys,values=parse(line)
        labels,target=parse(ref)
        assert keys==labels
        np.testing.assert_allclose(values,target,rtol=3e-6,atol=1e-14,equal_nan=False)
    print('PASS',name)
PY
