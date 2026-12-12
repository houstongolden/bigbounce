"""Check all two-solver readout, projection and quadrature receipts."""
from pathlib import Path
import numpy as np

root = Path(__file__).parent
rows = [s.split() for s in (root/'transport-window.txt').read_text().splitlines()]
data = {(m,float(f),float(w),int(n),label,lower):np.array(rest,float)
        for _,m,f,w,n,label,lower,*rest in (r for r in rows if r[0]=='pair')}
direct = [float(r[3]) for r in rows if r[0]=='direct']
assert len(direct)==6 and max(direct)<1e-11
assert len(data)==768 and len(rows)==790
factors = [-1,0,.5,1,1.05,1.1,1.5,2]
widths = [.00025,.001,.004]
errors,refine = [],[]
for (m,f,w,n,label,lower),v in data.items():
    assert f in factors and w in widths and n in (12,24,64,128)
    assert m in ('Radau','DOP853') and label in ('root','locked')
    assert lower in ('kinetic','expansion') and np.all(np.isfinite(v))
    total,reference,residual,hi,lo,cond,value,slope,size,weak = v
    np.testing.assert_allclose(total,np.hypot(value,slope),rtol=1e-12,atol=0)
    assert 0<residual<=total and 0<lo<=residual/size<=hi and cond<4
    if n==128:
        refine.append(abs(v-data[m,f,w,64,label,lower])/abs(v))
        errors.append(abs(v-data['Radau',f,w,n,label,lower])/abs(v))
        if w==.001 and label=='locked':
            assert .921<residual/total<.925 and 480000<hi/lo<508000
print('Maximum relative change with quadrature refinement',np.max(refine))
print('Maximum relative change across solvers',np.max(errors))
print('Maximum direct full-state error',max(direct))
assert np.max(refine)<1e-6 and np.max(errors)<1e-5
