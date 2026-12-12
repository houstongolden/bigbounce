"""Replay the transport decomposition identities on all recorded comparisons."""
from pathlib import Path
import numpy as np

root = Path(__file__).parent
rows = [s.split() for s in (root/'propagation.txt').read_text().splitlines()]
waves = {(m,float(f),label,lower):np.array([theta,*rest],float)
         for kind,m,f,label,theta,lower,*rest in (r for r in rows if r[0]=='wave')}
origins = {(r[1],float(r[2])):float(r[7]) for r in rows if r[0]=='background'}
direct = [float(r[2]) for r in rows if r[0]=='direct']
assert len(waves)==128 and len(origins)==16 and len(direct)==2 and max(direct)<1e-11
factors = [-1,0,.5,1,1.05,1.1,1.5,2]
errors = []
for f in factors:
    for label in ('high','low','root','locked'):
        for lower in ('kinetic','expansion'):
            pair = []
            for m in ('DOP853','Radau'):
                row = waves[m,f,label,lower]
                assert len(row)==26 and np.all(np.isfinite(row))
                pair.append(row)
                total = row[10:12]
                parts = row[12:22].reshape(5,2)
                np.testing.assert_allclose(parts.sum(axis=0),total,rtol=1e-9,atol=1e-16)
                if label=='locked':
                    assert abs(row[0]+origins[m,f]-1.5491208500882307)<1e-14
                    assert -.008<total[1]/parts[0,1]<-.003
                if label in ('root','locked'):
                    assert row[23]*row[25]<0 and abs(total[0])>1e-10
                if label=='root':
                    assert (total[1]/parts[0,1]>0)==(f>=1.1)
            errors.append(np.max(abs(pair[0][2:]-pair[1][2:])))
            np.testing.assert_allclose(*pair,rtol=1e-6,atol=2e-13)
print('Max cross-method output difference',max(errors),'full state discrepancy',max(direct))
