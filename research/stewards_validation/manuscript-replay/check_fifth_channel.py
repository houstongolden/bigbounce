"""Verify fifth and joint fifth/seventh fits across backgrounds and solvers."""
from pathlib import Path
import numpy as np

root = Path(__file__).parent
rows = [r.split() for r in (root/'fifth-channel.txt').read_text().splitlines()]
single = {(m,float(f),label,int(k)):np.array(rest,float) for m,f,label,k,*rest in rows
          if m in ('DOP853','Radau')}
joint = {(m,float(f),label,int(k)):np.array(rest,float) for _,m,f,label,k,*rest in rows if _=='joint'}
assert len(rows)==208 and len(single)==len(joint)==96
factors = [-1.,0.,.5,1.,1.05,1.1,1.5,2.]
def fractions(m,f,label,k):
    key = m,f,label,k
    a,b = single[key],joint[key]
    assert np.isfinite(a).all() and np.isfinite(b).all()
    return np.stack([a[3:8:2],np.linalg.norm(b[1:7].reshape(3,2),axis=1)])/a[2:8:2]

if __name__=='__main__':
    for label in ('locked','weak'):
        for k in (2,3,4):
            results = []
            for f in factors:
                a,b = [fractions(m,f,label,k) for m in ('DOP853','Radau')]
                np.testing.assert_allclose(a,b,rtol=1e-5,atol=1e-13)
                assert a[0,0]<=a[1,0]+1e-12
                if k==2:
                    np.testing.assert_allclose(a[0],a[1],rtol=1e-9)
                results.append(a)
            print(label,k,'min',np.min(results,axis=0),'max',np.max(results,axis=0))
