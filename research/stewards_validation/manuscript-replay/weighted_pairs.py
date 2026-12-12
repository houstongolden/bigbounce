"""Compare equal thirds with a reweighted pair oracle on both archived grids."""
from itertools import combinations
import numpy as np
from scipy.optimize import brentq
from pairs import root, load, measure, fit, caps

if not __debug__:
    raise RuntimeError('Assertions required')


def best_pair(record,cap,indices):
    A = np.array(record['A']).reshape(3,2,2)[list(indices)]
    y = np.array(record['y']).reshape(3,2)[list(indices)]
    scale = np.linalg.norm(y)
    A,y = A/scale,y/scale

    def cost(w):
        wt = np.sqrt([w,1-w])
        x = fit((wt[:,None,None]*A).reshape(4,2),(wt[:,None]*y).ravel(),cap)
        return np.sum((A@x-y)**2,axis=1)

    def derivative(w):
        p,q = cost(w)
        return p-q

    if derivative(0)<=0:
        w = 0.
    elif derivative(1)>=0:
        w = 1.
    else:
        w = brentq(derivative,0.,1.,xtol=1e-15)
    values = cost(w)
    lower = np.dot([w,1-w],values)
    upper = max(values)
    assert upper-lower<=max(1e-19,lower*1e-6),(w,lower,upper)
    return scale*np.sqrt(lower),scale*np.sqrt(upper),w


def compare(r,c):
    scores,original = measure(r,c)
    choices = [best_pair(r,c,ij) for ij in combinations(range(3),2)]
    lo,hi = [max(row[i] for row in choices) for i in (0,1)]
    ratio = scores[-1]/np.sqrt(3)/lo
    assert ratio<=original*(1+1e-7) and ratio>=original/np.sqrt(2)*(1-1e-7)
    assert scores[-1]/np.sqrt(3)>hi or ratio<1
    return ratio,original,hi/lo-1


if __name__=='__main__':
    for label in ('midpoint','quarter'):
        for c in caps:
            rows=np.array([compare(r,c) for r in load(label)])
            ratios,orig,error=rows.T
            print(label,c,'wins',sum(ratios>1),'original',sum(orig>1),
                  'min med max',min(ratios),np.median(ratios),max(ratios),
                  'max bracket',max(error),flush=True)
    scales = np.loadtxt(root/'early-scales.txt').reshape(2,16,4)
    for label,rows in zip(('quarter','midpoint'),scales,strict=True):
        records = load(label)
        np.testing.assert_array_equal(rows[:,2],[r['theta'] for r in records])
        assert min(rows[:,3])>0
        for radius in (1e-6,1e-5,1e-4,1e-3,1e-2,.1,1.):
            result = np.array([compare(r,radius/s) for r,s in zip(records,rows[:,3],strict=True)])
            gains,original,error = result.T
            print('absolute',label,radius,'wins',sum(gains>1),'equal-wins',sum(original>1),
                  'median',np.median(gains),'max bracket',max(error),flush=True)
