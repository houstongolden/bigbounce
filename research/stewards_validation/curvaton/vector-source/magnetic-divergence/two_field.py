"""Primary-field normal magnetic curvature including an independent stationary spectator."""
import json
from pathlib import Path
import numpy as np
from scipy.special import roots_legendre
from vacuum_slice import AS

def velocity(p):
    return 2-1j*p+1j/(p+1j)

def entropy_power(g,n):
    nodes,weights=roots_legendre(n)
    initial=np.log(2/g)
    span=np.log(g)
    total=0.
    for logq,wq in zip(initial+span*(nodes+1)/2,span*weights/2):
        q=np.exp(logq)
        p=np.exp(initial+(logq-initial)*(1+nodes[:,None])/2)
        wp=(logq-initial)*weights[:,None]/2
        k2=(p-q)**2+2*p*q*(1+nodes)
        transverse=(p*q)**2*(1-nodes**2)/k2
        # The two Wick contractions cancel the half-domain symmetrization factor.
        # κ δσ_p δσ_q /2 contributes 3/2 times the primary mode amplitudes.
        kernel2=transverse*abs(1.5*(velocity(p)-velocity(q)))**2
        total+=wq*np.sum(wp*(weights/2)*kernel2*(1+p*p)*(1+q*q))
    return AS**2*total/16

def pair(p,q):
    k=p+q
    if not np.any(k):
        return None  # helicity is undefined at zero external momentum
    geom=np.linalg.norm(np.cross(p,q))**2/(k@k)
    diff=velocity(np.linalg.norm(p))-velocity(np.linalg.norm(q))
    return geom*abs(1.5*diff*.7*np.exp(.4j)/4)**2

if __name__=='__main__':
    p=np.array([1,1,0])
    q=np.array([0,1,2])
    assert pair(p,p)==0 and pair(p,-p) is None and pair(p,np.array([0,1,1]))==0
    direct=pair(p,q)
    previous=json.loads(Path(__file__).with_name('vacuum-slice.json').read_text())['rows']
    rows={}
    for g,row in previous.items():
        values=[entropy_power(int(g),n) for n in [64,128,192]]
        assert abs(values[-2]/values[-1]-1)<2e-8
        primary=row['endpoint_vacuum']
        combined=primary+values[-1]
        rows[g]=dict(primary=primary,spectator=values[-1],unrelated_vacua_total=combined,
                     spectator_fraction=values[-1]/combined,spectator_by_order=values)
    out=dict(sound_speed=1,scalar_amplitude=AS,orders=[64,128,192],pair_power=direct,rows=rows)
    Path(__file__).with_name('two-field.json').write_text(json.dumps(out,indent=2)+'\n')
    print(direct,rows['32'],rows['10000'])
