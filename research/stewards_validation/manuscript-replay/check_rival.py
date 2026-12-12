"""Check numerical agreement, frozen controls and nested fits."""
from pathlib import Path
import numpy as np

root = Path(__file__).parent
raw = (root/'rival-results.txt').read_text().splitlines()
assert raw[:11]==(root/'rival_frozen.txt').read_text().splitlines()
rows = [s.split() for s in raw if not s.startswith('background')]
assert len(rows)==160
data = {(m,float(f),angle,rule):np.array(x,float) for m,f,angle,rule,*x in rows}
rules = ['free','momentum','both','entry','tensor']
factors = [-1.,0.,.5,1.,1.05,1.1,1.5,2.]
errors = []
for f in factors:
    for name in ['weak','locked']:
        for solver in ['DOP853','Radau']:
            free,mom,both,entry,tensor = [data[solver,f,name,k] for k in rules]
            assert abs(free[4]/free[1]-1)<2e-6
            assert both[4]<=mom[4]<=free[4]+1e-16
            assert entry[9]<1e-13
            assert np.all(tensor[10:12]==0)
            if name=='locked':
                assert free[4]/free[3]>.92 and mom[4]/mom[3]<8e-5
                assert max(mom[6]/mom[5],mom[8]/mom[7])<.0023
                assert .035<entry[4]/entry[3]<.115 and tensor[4]/tensor[3]>.87
        for k in rules:
            x,y = [data[m,f,name,k][3:9] for m in ('DOP853','Radau')]
            assert np.all(x>0) and np.all(y>0)
            errors.append(np.max(abs(x/y-1)))
print('Max relative difference of signal and residual norms',max(errors))
assert max(errors)<.001
full = [line.split() for line in (root/'rival-direct.txt').read_text().splitlines() if line.startswith('full')]
assert len(full)==6
for _,method,name,k,norm,original in full:
    assert float(original)==data['DOP853',1.,name,k][4]
    assert abs(float(norm)/float(original)-1)<1e-6
print('Full checks',len(full))
