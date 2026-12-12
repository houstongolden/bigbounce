"""Use archived ADM backgrounds on both sides of the smooth switch."""
from pathlib import Path
from math import exp,sqrt
import sys, inspect
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import smooth_exterior_bridge as b

if not __debug__:
    raise RuntimeError("enable assertions")
early,cut,end=-5.1,-.16,.0931431588607898
k0,unit=8.906660565627987e-6,1.094606789093913e-5
initial=np.array([.8192279148168076,-.46656965309535636])

def transfer(sample,axis,k,edges,method,shifted):
    def flow(phi,v):
        z,P=v[:2],v[2:4]
        w=sample(phi)
        H,s,D,C,F,G,y=(w[n] for n in ('H','shear','D','scalar_kinetic','F','G','y'))
        vol=exp(3*w['alpha'])
        q=(k*exp(-axis(phi)))**2
        d=3*s
        assert C>0 and y>0 and w['scalar_gradient']>0
        if shifted:
            # p = u - d*z, where vol*d is constant.
            L=d*d+G*q
            a=(D*P/vol*unit-L*z)/C
            dz=d*z+D*a
            dP=vol/unit*((F*q-3*d*d)*z+L*a)-d*P
        else:
            u=P*unit/vol
            a=(D*u-(d*(D+d)+G*q)*z)/C
            dz=d*z+D*a
            xi=u+dz-(2*D+d)*a
            dP=vol/unit*(F*q*z+G*q*a-d*xi)
        speed=sqrt(w['scalar_gradient']/C)
        return np.r_[dz,dP,speed*sqrt(q)]/y
    def shear(t):
        w=sample(t)
        return 3*w['shear']*exp(3*w['alpha'])/unit if shifted else 0.
    v=np.array([1.,0.,-shear(edges[0]),1.,0.])
    for lo,hi in zip(edges,edges[1:]):
        sol=solve_ivp(flow,(lo,hi),v,method=method,rtol=2e-10,atol=1e-13,dense_output=(lo==early))
        assert sol.success
        if lo==early:
            # Only count reversals supported by separated, non-small samples.
            z=sol.sol(np.linspace(lo,hi,4001))[:2]
            def changes(row):
                selected=row[abs(row)>1e-4*np.max(abs(row))]
                return int(np.count_nonzero(np.diff(np.sign(selected))))
            flips=tuple(map(changes,z))
        v=sol.y[:,-1]
    v[2:4]+=shear(edges[-1])*v[:2]
    M=v[:4].reshape(2,2)
    return M,v[-1],flips

def tensor(sample,axis,edges,x):
    def flow(t,x):
        w=sample(t)
        V=exp(3*w['alpha'])
        return np.array([unit*x[1]/V,-V*w['F']*(k0*exp(-axis(t)))**2*x[0]/unit])/w['y']
    for a,b0 in zip(edges,edges[1:]):
        sol=solve_ivp(flow,(a,b0),x,rtol=2e-12,atol=1e-15,method='DOP853')
        assert sol.success
        x=sol.y[:,-1]
    return x

def safe_switch(phi,left,right):
    z=(phi-left)/(right-left)
    if z<=0: return 0.,0.
    if z>=1: return 1.,0.
    return b.switch(phi,left,right)

for width in (.005,.01,.015,.02):
    left,right=b.RESCALED_CUT-width,b.RESCALED_CUT+width
    assert safe_switch(np.nextafter(left,right),left,right)==(0.,0.)
    assert safe_switch(np.nextafter(right,left),left,right)==(1.,0.)

# Rebuild the same constructor at each prescribed seed by changing only calibration.
src=inspect.getsource(b.legs)
line="seed = brentq(lambda s: fraction(s) - .01, 0, 1e-5, xtol=5e-17)"
assert src.count(line)==1
def check(fixed,method):
    namespace=dict(vars(b),fixed=fixed)
    exec(src.replace(line,"seed = fixed"),namespace)
    constructor=b.legs if fixed is None else namespace["legs"]
    seed,ext,interior,anchor=constructor(method)
    print(method,flush=True)
    print("seed",seed,"early H,y exterior and original",*ext(cut)[1:3],*interior(cut)[1:3],flush=True)
    def original(t):
        N,H,y,dh,dy=interior(t)
        return b.reconstruct(y,H,dh,dy,N,seed,1.,0.)
    star=brentq(lambda t:original(t)['D'],0,.01)
    w=original(star)
    k=3*w['shear']*exp(anchor(star))/sqrt(-w['G'])
    print("crossing field",star,"tuned comoving k",k,flush=True)
    rows=[]
    for width in (.005,.01,.015,.02):
        l,r=b.RESCALED_CUT-width,b.RESCALED_CUT+width
        sample,_=b.make_bridge(seed,ext,interior,l,r,method,switch_profile=safe_switch)
        axis=b.axial_log_scale(sample,anchor(r),r,early,end,method)
        target=tensor(original,anchor,[cut,r],initial)
        needed=tensor(sample,axis,[r,l,cut],target)
        prepared=tensor(sample,axis,[cut,early],needed)
        replay=tensor(sample,axis,[early,cut,l,r],prepared)
        print("early tensor pair",*prepared,"replay error",max(abs(replay-target)),flush=True)
        np.testing.assert_allclose(replay,target,rtol=1e-7,atol=1e-10)
        naive=tensor(sample,axis,[cut,l,r],initial)
        np.testing.assert_allclose(tensor(sample,axis,[cut,l,r],needed),target,rtol=1e-10)
        print("width",width,"target A P",*target,"required",*needed,"naive minus target",*(naive-target),flush=True)
        assert np.linalg.norm(naive-target)>1e-5
        edges=[early,cut,l,r,0,star,end]
        M,phase,flips=transfer(sample,axis,k,edges,"DOP853",False)
        print("phase",phase,"matrix",*M.flat,"det",np.linalg.det(M),flush=True)
        N,alt,check=transfer(sample,axis,k,edges,"DOP853",True)
        print("shifted error",np.max(abs(M-N)),"phase error",abs(phase-alt),flush=True)
        np.testing.assert_allclose(M,N,rtol=1e-6,atol=1e-7)
        assert abs(np.linalg.det(M)-1)<1e-6 and abs(phase-alt)<1e-6

        print("scalar entry-column sign changes",*flips,"shifted",*check,flush=True)
        assert flips==check and min(flips)>=8
        assert 39<phase<40
        rows.append([*M.flat,phase,*needed])
    return np.array(rows)

if __name__=="__main__":
    for fixed in (None,1.7725099365127051e-6,1.7725104203235656e-6):
        main=check(fixed,"DOP853")
        if fixed is not None:
            alt=check(fixed,"Radau")
            print("max background relative change",np.max(abs(alt/main-1)),flush=True)
            np.testing.assert_allclose(main,alt,rtol=1e-5,atol=1e-11)
