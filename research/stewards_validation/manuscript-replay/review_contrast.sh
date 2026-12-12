#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS >/dev/null
base="$PWD/run/contrast"
work="$base/research/stewards_validation/cubic-clock-persistence"
mkdir -p "$work" "$base/papers"
cp -R cubic/packet "$base/papers/cubic-boundary-response"
cp cubic/contrast/* "$work/"
cd "$work"
unset PYTHONPATH
for n in 16 32; do
    DIFF_GRID=$n python3 -B quintic.py refined contrast > "$base/grid-$n.txt"
done
python3 - "$base" <<'PY'
from pathlib import Path
import sys
import numpy as np
base = Path(sys.argv[1])
ref = Path('exit-contrast.txt').read_text().splitlines()
def parse(line):
    words, values = [], []
    for field in line.split():
        try:
            values.append(float(field))
        except ValueError:
            words.append(field)
    assert np.isfinite(values).all()
    return words, values
assert len(ref)==30
for i,n in enumerate([16,32]):
    lines = (base/f'grid-{n}.txt').read_text().splitlines()
    assert len(lines)==15
    for line, expected in zip(lines,ref[15*i:15*i+15],strict=True):
        words,values = parse(line)
        labels,target = parse(expected)
        assert words==labels
        np.testing.assert_allclose(values,target,rtol=2e-6,atol=2e-14,equal_nan=False)
        if ' B ' in line:
            assert values[-1]<0
            print(n,*words[:2],values[-1])
PY
