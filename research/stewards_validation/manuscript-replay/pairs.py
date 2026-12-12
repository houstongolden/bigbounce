"""Recompute the cap sweep from the measured two-column responses."""
import json
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from heldout import fit

if not __debug__:
    raise RuntimeError('Assertions required')
root = Path(__file__).resolve().parent
labels = ['AB','AC','BC']
caps = [0.,.1,1.,10.,100.,1000.,np.inf]
subsets = [np.array([0,1,2,3]),np.array([0,1,4,5]),np.array([2,3,4,5]),np.arange(6)]


def load(name):
    return [json.loads(line) for line in (root/(name+'.jsonl')).read_text().splitlines()]


def measure(record,c):
    A = np.array(record['A'])
    y = np.array(record['y'])
    solutions = [fit(A[s],y[s],c) for s in subsets]
    costs = np.array([np.sum((A[s]@x-y[s])**2) for s,x in zip(subsets,solutions)])
    common = (A@solutions[-1]-y)**2
    excess = np.array([sum(common[s]) for s in subsets[:3]])-costs[:3]
    assert min(excess)>=-1e-10*costs[-1]
    np.testing.assert_allclose(2*costs[-1],sum(costs[:3])+sum(excess),rtol=1e-10,atol=0)
    return np.sqrt(costs),np.sqrt((2/3)*costs[-1]/max(costs[:3]))


def report(records):
    assert [r['i'] for r in records]==list(range(16))
    for c in caps:
        rows = [measure(r,c) for r in records]
        g = np.array([row[1] for row in rows])
        winners = Counter(labels[np.argmax(row[0][:3])] for row in rows)
        print(c,'wins',sum(g>1),'min median max',*(format(z,'.7g') for z in
              (min(g),np.median(g),max(g))),'pairs',dict(winners))
        if np.isinf(c):
            print('exit pairs only median',np.median([v[3]*np.sqrt(2/3)/max(v[1:3]) for v,_ in rows]))


if __name__=='__main__':
    old,new = load('midpoint'),load('quarter')
    prior = np.loadtxt(root/'forward-data.txt',usecols=1)
    for r in new:
        np.testing.assert_allclose(r['theta'],(r['i']+.25)*np.pi/16)
        assert min(abs(prior-r['theta']))>1e-6
    both = load('quarter-unit-partial')
    assert len(both)==14
    discrep = max(abs(measure(r,c)[1]/measure(new[i],c)[1]-1)
                  for i,r in enumerate(both) for c in caps)
    print('unit vs half max relative ratio change',discrep)
    assert discrep<1e-6
    assert [r['i'] for r in load('quarter-radau')]==[0,8,14]
    for r in load('quarter-radau'):
        assert r['method']=='Radau'
        for c in caps:
            s,t = measure(r,c)
            u,v = measure(new[r['i']],c)
            np.testing.assert_allclose(s,u,rtol=1e-5,atol=1e-15)
            np.testing.assert_allclose(t,v,rtol=1e-5,atol=0)
    replay = np.array([measure(r,c)[0][1:] for r in old for c in (0.,.1,1.,10.,np.inf)])
    np.testing.assert_allclose(replay,np.loadtxt(root/'heldout-triple.txt',usecols=[4,5,6]),rtol=1e-7,atol=0)
    for name,records in [('midpoint',old),('quarter',new)]:
        print(name)
        report(records)
    for r in new:
        def diff(c):
            return measure(r,c)[1]-1
        limit = max(np.linalg.norm(fit(np.array(r['A'])[s],np.array(r['y'])[s],np.inf)) for s in subsets)
        grid = np.r_[0,np.geomspace(min(1e-4,limit/1e4),limit,257)]
        vals = [diff(c) for c in grid]
        roots = [brentq(diff,a,b) for a,b,x,y in zip(grid,grid[1:],vals,vals[1:]) if (x>0)!=(y>0)]
        print('index',r['i'],'saturation',format(limit,'.7g'),'crossings',*[format(x,'.7g') for x in roots])
