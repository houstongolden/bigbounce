#!/bin/bash
set -euo pipefail
out=${1:?supply a fresh build directory}
mkdir "$out"
python3 - "$out/check.cpp" <<'PY'
from pathlib import Path
import sys
s=Path('../axial-expansion-bracket/mpfr_check.cpp').read_text()
s=s[:s.index('    for(int clock=0;clock<3;clock++){')]
for a,b in [('bool step(I t','bool stage();\nbool step(I t'),
            ('if(ok)break;', 'if(ok){if(!stage())return false;break;}'),
            ('model?4+9*3:3','model?7:3')]:
    assert s.count(a)==1,a
    s=s.replace(a,b)
s+="""
    // T = R*zeta + U*u in the current boundary-adjusted basis.
    J R=v[4],U=v[5],Jcoef=d*(D+d)+G*q;
    J m11=d-D*Jcoef/C,m12=D*D/C,m21=F*q-d*d-Jcoef*Jcoef/C,m22=D*Jcoef/C-d-3*H;
    rates.insert(rates.end(),{(Jcoef/C-R*m11-U*m21)/y,((0-D)/C-R*m12-U*m22)/y,(0-2*(H+2*s))*v[6]/y});
}
"""
Path(sys.argv[1]).write_text(s+Path('elapsed_guard.cpp').read_text())
PY
c++ -std=c++17 -O3 "$out/check.cpp" $(pkg-config --cflags --libs mpfr) \
    -I"$(brew --prefix gmp)/include" -L"$(brew --prefix gmp)/lib" -o "$out/check"
"$out/check"
