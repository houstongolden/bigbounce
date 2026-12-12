"""Check harmonic selection and the frozen out-of-fit solver comparison."""
from pathlib import Path
import numpy as np


def rows(name):
    return [s.split() for s in Path(__file__).with_name(name).read_text().splitlines()]


x = 2*np.pi*np.arange(32)/32
c,s = np.cos,np.sin
for n,sign in [(0,0),(2,1),(4,-1),(6,0)]:
    factors = [c(3*x)*c(x)*c(n*x),c(3*x)*s(x)*s(n*x),
               s(3*x)*s(x)*c(n*x),s(3*x)*c(x)*s(n*x)]
    np.testing.assert_allclose(2*np.mean(factors,axis=1),
                               .5*np.array([abs(sign),-sign,sign,abs(sign)]),atol=2e-15)

fits = rows('modes-fits.txt')
events = rows('modes-replay.txt')
assert len(fits)==16 and len(events)==128
times = [-.1,-.05,-.020392528009241486,-.0159,0.,.03,.06,.0931431588607898]
differences,held = [],[]
for j in range(8):
    blocks = []
    for i,solver in enumerate(('DOP853','Radau')):
        k = i*8+j
        fit = fits[k]
        assert fit[0]==solver and fit[1:4]==fits[j][1:4] and int(fit[4])==4
        assert float(fit[13])<5e-14 and float(fit[11])<5e-12
        batch = events[k*8:k*8+8]
        assert all(r[:4]==fit[:4] for r in batch)
        data = np.array([r[4:] for r in batch],float)
        np.testing.assert_array_equal(data[:,0],times)
        assert np.all(np.isfinite(data)) and np.min(data[:,3])>1e-9
        idx = [2,7] if fit[3]=='pair' else [2,3,7]
        residual = np.linalg.norm(data[idx,1:3])
        if i==0:
            np.testing.assert_allclose(residual,float(fit[11]),rtol=1e-6,atol=1e-18)
        assert residual<5e-12
        held.extend(np.linalg.norm(data[[0,1,4,5,6],1:3],axis=1))
        blocks.append(data[:,1:3])
    differences.append(np.max(np.abs(blocks[0]-blocks[1])))
assert len({tuple(f[1:4]) for f in fits})==8
assert min(held)>1e-10 and max(differences)<3e-14
print('Minimum outside fit',min(held),'maximum component disagreement',max(differences))
