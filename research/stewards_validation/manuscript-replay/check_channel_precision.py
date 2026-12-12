"""Regression checks against the original equal and zero precision fits."""
from check_fifth_channel import root,fractions,factors
import numpy as np

rows = [r.split() for r in (root/'channel-precision.txt').read_text().splitlines()]
data = {(m,float(f),label,float(w)):np.array(rest,float)
        for m,f,label,w,*rest in rows if m!='background'}
weights = [0.,.001,.01,.03,.1,.3,1.,3.]
assert len(rows)==272 and len(data)==256


def distance(v,w):
    floor,span,k = v[4:7]
    return np.hypot(floor,span*w*k/np.hypot(1.,w*k))


def required_weight(v,radius):
    floor,span,k = v[4:7]
    delta = (2*radius)**2-floor**2
    if delta<=0:
        return 0.
    if delta>=span**2:
        return np.inf
    return np.sqrt(delta/(span**2-delta))/k


if __name__=='__main__':
    for label in ('locked','weak'):
        ratios = []
        for f in factors:
            for method in ('DOP853','Radau'):
                a = np.array([data[method,f,label,w] for w in weights])
                assert np.isfinite(a).all()
                assert (np.diff(a[:,:4],axis=0)>=-1e-12).all()
                assert (a[:,1]<=a[:,0]).all() and (a[:,0]<=a[:,2]).all() and (a[:,0]<=a[:,3]).all()
                for j in (0,1):
                    old = fractions(method,f,label,j+3)
                    np.testing.assert_allclose(a[[0,6],j],old[:,0],rtol=1e-6,atol=1e-13)
                np.testing.assert_allclose(a[:,0],distance(a[0],np.array(weights)),rtol=1e-7,atol=1e-13)
                limits = [required_weight(a[0],r) for r in (.01,.05)]
                np.testing.assert_allclose(distance(a[0],np.array(limits)),[.02,.1],rtol=1e-12,atol=0)
                ratios.append(limits)
            for w in weights:
                np.testing.assert_allclose(data['DOP853',f,label,w][:4],data['Radau',f,label,w][:4],
                                           rtol=1e-5,atol=1e-12)
        print(label,'weight thresholds',np.min(ratios,axis=0),np.max(ratios,axis=0))
