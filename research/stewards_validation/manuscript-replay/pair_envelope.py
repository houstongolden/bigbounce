"""Bound between-grid changes of winner using nested feasible sets."""
import numpy as np
from pairs import load,root,measure

if not __debug__:
    raise RuntimeError('Assertions required')


def bounds(r,c):
    lengths,_ = measure(r,c)
    return lengths[3]/np.sqrt(3),max(lengths[:3])/np.sqrt(2)


def cover(r,lo,hi,positive):
    # Both curves are nonincreasing. Their ratio need not be.
    stack = [(lo,hi,bounds(r,lo),bounds(r,hi))]
    n = 0
    margin = np.inf
    while stack:
        a,b,left,right = stack.pop()
        n += 1
        gap = right[0]-left[1] if positive else right[1]-left[0]
        if gap>0:
            margin = min(margin,gap)
            continue
        assert np.isfinite(b) and n<50000 and b-a>1e-11
        mid = (a+b)/2
        center = bounds(r,mid)
        stack.extend([(a,mid,left,center),(mid,b,center,right)])
    return n,margin


if __name__=='__main__':
    rows = [line.split() for line in (root/'pair-results.txt').read_text().splitlines() if line.startswith('index')]
    for row,r in zip(rows,load('quarter'),strict=True):
        assert int(row[1])==r['i']
        high = 1.01*float(row[3])
        np.testing.assert_allclose(bounds(r,high),bounds(r,np.inf),rtol=1e-10,atol=0)
        cuts = np.array(row[5:],float)
        for j,(a,b) in enumerate(zip([0,*list(cuts*1.001)],[*list(cuts*.999),high],strict=True)):
            assert b>a
            print(r['i'],a,b,'triple' if j%2 else 'pair',*cover(r,a,b,j%2),flush=True)
