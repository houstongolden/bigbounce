"""Positive gamma-mixture evaluation of the projected Gaussian noise tail."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import chi2

HERE=Path(__file__).resolve().parent


def mixture(eig, threshold):
    eig=np.asarray(eig)
    scale=eig.min()
    ratios=1-scale/eig
    probabilities=[float(np.prod(np.sqrt(scale/eig)))]
    cumulants=[]
    for j in range(1,10001):
        cumulants.append(.5*np.sum(ratios**j))
        probabilities.append(np.dot(cumulants,probabilities[::-1])/j)
        if sum(probabilities)>1-1e-12:
            break
    mass=sum(probabilities)
    assert 1-1e-12<mass<1+1e-13
    dof=len(eig)+2*np.arange(len(probabilities))
    tail=float(np.dot(probabilities,chi2.sf(threshold/scale,dof)))
    return dict(tail_sum=tail,omitted_mass=max(0.,1-mass),terms=len(probabilities))


if __name__=='__main__':
    d=json.loads((HERE/'results.json').read_bytes())
    control=mixture([2.,2.,2.],5.)
    np.testing.assert_allclose(control['tail_sum'],chi2.sf(2.5,3))
    out=mixture(d['eigenvalues'],d['observed_gain'])
    mc=d['uniform_envelope']
    probability=out['tail_sum']
    z=(mc['count']-mc['trials']*probability)/np.sqrt(mc['trials']*probability*(1-probability))
    assert abs(z)<5
    out['monte_carlo_z']=float(z)
    (HERE/'envelope.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
