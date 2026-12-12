"""Sensitivity at fixed background, common early energy and scaled wavenumber."""
import numpy as np
from clock_phase import d,params,early,metrics,fit,roots
k0=d['fixed_k']
def radius():
    *_,F,G,K,D,B,C,m=params(early)
    return np.hypot(.8192279148168076*K*np.sqrt(F),-.46656965309535636*m)
base=radius()
for ratio in (.25,.5,.75,1.,1.25,1.5,2.,3.,4.):
    d['fixed_k']=k0*ratio
    # Rescale each entire response by the cube of the linear
    # normalization to hold initial quadratic energy fixed across k.
    normalization=(base/radius())**3
    curves=fit(0.,'DOP853')*normalization
    check=fit(.21,'DOP853')*normalization
    def score(z):
        return metrics(z[0,1],z[3,1])
    np.testing.assert_allclose(score(curves),score(check),atol=1e-9,rtol=1e-8)
    print(ratio,'roots',len(roots(curves[0,1])),len(roots(curves[3,1])),'metrics',*score(curves),flush=True)
