"""Compare the complete metric expansion with the pinned transfer solver."""
import hashlib
from pathlib import Path
import sys
import numpy as np
import sympy as s
import direction_adm as adm

root=Path(sys.argv[1]).resolve()
for name,digest in {
    "axial_dhost":"1ccd885e6f12fb6a1bd2c2868a3142ed2a01668903d6ee144443fdef6ba967bd",
    "regular_axial":"3ad101400fe12e91538c76a1d430c73260d44b2395bf85d0dab4dc70da8f7b82",
    "oblique_dhost":"d2979f4e94225ee754268420fced61824ce8a6ec8d81ca6feb5d29fb93e0482a"
}.items():
    assert hashlib.sha256((root/(name+".py")).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(root))
import oblique_dhost as src

variables=[adm.z,adm.c,adm.o,adm.u,adm.v,adm.w,adm.a,adm.x,adm.r,adm.t]
params=[adm.ell,adm.p,adm.d,adm.m,adm.b,adm.X,adm.g,adm.V,adm.F,adm.G,adm.k]
matrix=s.lambdify(params,s.hessian(adm.L+adm.gradient,variables)/2,'numpy')
worst=0.
count=0
for h0,shear,b,X,g,V,F,G in [
    (.11,.03,.04,.02,1.3,-.03,1.2,-.3),
    (-.12,-.04,-.06,.01,.6,.01,.9,0.),
    (0.,.05,.12,.03,1.1,-.02,1.,1.)]:
    scalar=((1-g)*X+5*X**2-V,X*(1-g+10*X),X*(1-g+30*X),F,G)
    for sn,cs in [(0.,1.),(.6,.8),(.8,-.6),(1.,0.)]:
        n=np.array([sn,0.,cs])
        d=1.5*shear*sn**2
        for h in [h0,b/2+shear-d]:
            ell=h+(2-3*sn**2)*shear
            p=h-shear+d
            m=-3*shear*sn*cs
            for k in (0.,.03,1.,7.):
                expected=matrix(ell,p,d,m,b,X,g,V,F,G,k)
                actual=src.quadratic_adm_matrix(h,shear,n,k*k,b,scalar)
                np.testing.assert_allclose(actual,expected,rtol=2e-13,atol=2e-13)
                worst=max(worst,np.max(np.abs(actual-expected)))
                count+=1
assert count==96
print(f'{count} full 10x10 matrices passed. Maximum absolute difference {worst:.4g}')
