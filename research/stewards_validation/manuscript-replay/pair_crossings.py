"""Check changes of winner with a boundary search independent of the SVD fit."""
import numpy as np
from scipy.optimize import minimize_scalar
from pairs import load,measure,subsets,root
import matplotlib.pyplot as plt

if not __debug__:
    raise RuntimeError('Assertions required')


def distance(A,y,c):
    # Unconstrained solution from a thin QR factorization.
    Q,R = np.linalg.qr(A)
    h = np.linalg.solve(R,Q.T@y)
    if np.linalg.norm(h)<=c:
        return np.linalg.norm(A@h-y)
    # All constrained solutions are on the circle. Refine every sampled local minimum.
    u = np.arange(1024)*2*np.pi/1024
    step = u[1]
    trial = A@(c*np.stack([np.cos(u),np.sin(u)]))-y[:,None]
    values = np.sum(trial**2,axis=0)
    loc = u[(values<=np.roll(values,-1)) & (values<=np.roll(values,1))]
    def objective(a):
        return np.sum((A@(c*np.array([np.cos(a),np.sin(a)]))-y)**2)
    candidates = [minimize_scalar(objective,method='bounded',bounds=(t-step,t+step),
                                  options={'xatol':1e-15}) for t in loc]
    assert candidates and all(c.success for c in candidates)
    return np.sqrt(min(c.fun for c in candidates))


def ratio(r,c):
    A,y = np.array(r['A']),np.array(r['y'])
    lengths = [distance(A[s],y[s],c) for s in subsets]
    return np.sqrt(2/3)*lengths[-1]/max(lengths[:-1])


def main():
    new = load('quarter')
    other = {r['i']:r for r in load('quarter-radau')}
    rows = [s.split() for s in (root/'pair-results.txt').read_text().splitlines() if s.startswith('index')]
    assert len(rows)==len(new)
    fig,ax = plt.subplots(figsize=(8,5.9))
    fig.subplots_adjust(left=.12,right=.94,top=.77,bottom=.20)
    ink,teal,grey = '#142434','#00686b','#dbe4e9'
    fig.text(.045,.92,'How much freedom makes a third time useful?',weight='bold',color=ink,size=15)
    fig.text(.045,.85,'Teal shows where three samples beat the best pair per sample. Gray favors a pair.',
             color=ink,size=10)
    for i,row in enumerate(rows):
        crossings = list(map(float,row[5:]))
        assert int(row[1])==i and len(crossings)%2==1
        edges = [10,*crossings,1e5]
        for j,(lo,hi) in enumerate(zip(edges,edges[1:])):
            ax.barh(i,hi-lo,left=lo,color=teal if j%2 else grey,height=.73)
        for j,c in enumerate(crossings):
            for record in [new[i]]+([other[i]] if i in other else []):
                pair = np.array([ratio(record,c*f) for f in (.999,1.001)])
                assert (pair[0]<1<pair[1]) if j%2==0 else (pair[1]<1<pair[0])
                np.testing.assert_allclose(pair,[measure(record,c*f)[1] for f in (.999,1.001)],
                                           rtol=1e-5,atol=0)
            print(i,c,*pair)
    ax.set_xscale('log')
    ax.set_xlim(10,1e5)
    ax.set_ylim(15.65,-.65)
    ax.set_xticks([10,100,1000,10000,100000],['10','100','1,000','10,000','100,000'])
    ax.set_yticks(range(16))
    ax.tick_params(which='both',length=0,pad=5,labelsize=9,colors=ink)
    ax.spines[:].set_visible(False)
    ax.set_ylabel('New phase index',color=ink)
    ax.set_xlabel('Cap on the initial adjustment  ·  logarithmic scale',labelpad=9,color=ink)
    fig.text(.045,.045,'Numerical switching intervals for 16 waves. The cap is a sensitivity parameter in the reduced model.',
             color=ink,size=9)
    fig.savefig(root/'pair-crossings.png',dpi=180)


if __name__=='__main__':
    main()
