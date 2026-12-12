#!/bin/bash
set -euo pipefail
out=${1:?supply a new build directory}
mkdir "$out"
python3 - "$out/check.cpp" <<'PY'
from pathlib import Path
import sys
s=Path('../axial-expansion-bracket/mpfr_check.cpp').read_text().split('int main()')[0]
for a,b in [('bool step(I t','bool stage(I); void accept_phase();\nbool step(I t'),
            ('if(ok)break;', 'if(ok){if(!stage(h))return false;break;}'),
            ('return true;\n}\nvoid evolve','accept_phase(); return true;\n}\nvoid evolve')]:
    assert s.count(a)==1,a
    s=s.replace(a,b)
Path(sys.argv[1]).with_name('phase_stage.hpp').write_text(
    Path('axial_phase.cpp').read_text().split('int main()')[0])
Path(sys.argv[1]).write_text(s+Path('branch_phase.cpp').read_text())
PY
c++ -std=c++17 -O3 "$out/check.cpp" $(pkg-config --cflags --libs mpfr) \
    -I"$(brew --prefix gmp)/include" -L"$(brew --prefix gmp)/lib" -o "$out/check"
"$out/check"
