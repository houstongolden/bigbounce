"""Directly enclose all six values without using response-map columns."""
from pathlib import Path
from paper_wave import B,prepare,integrate,coefficients,entry,exit_phi

line = next(s for s in Path('two-output.txt').read_text().splitlines()
            if s.startswith('decimal witness '))
Z,Pz,a,P3 = map(B,line.split()[2:])
x,ratio = prepare()
unit = B('1.094606789093913e-5')*ratio
x[6:11] = [Z,Pz*unit,B(0),a,P3*unit]
t = entry
for target in (B(0),exit_phi):
    x = integrate(t,x,target,1)
    F,K,E,*_ = coefficients(target,x)
    out = [F,F+K,F+E]
    print('direct',*[z.str(12) for z in out],flush=True)
    assert all(abs(z)<B('8.93e-14') for z in out)
    t = target
