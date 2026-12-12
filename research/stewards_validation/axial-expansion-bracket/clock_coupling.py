"""Numerical spectator clock sensitivity at fixed background field events."""
import numpy as np
from signed_background import entry, exit_field, flow, solve_ivp, brentq
from orientation import trajectory

if not __debug__:
    raise RuntimeError('Assertions required')
seed = 1.7725099365127051e-6
sample = trajectory(seed)


def weight(t):
    u = (t-entry)/(exit_field-entry)
    return (4*u*(1-u))**3


def response(a,c,r,method='DOP853',direct=None):
    def point(t):
        state,y,w,D,d,C,Q = sample(t)
        X,q = y*y/2,Q*r*r
        F,G = 1+a*X**2+c*X**3,1-3*a*X**2-5*c*X**3
        tau = .0045*y**3/C
        return y,w,D,d,C,q,F,d*d+G*q,tau
    def rhs(t,z):
        y,w,D,d,C,q,F,L,_ = point(t)
        alpha = (D*w*z[1]-L*z[0])/C
        h = weight(t)
        first = (d*z[0]+D*alpha)/y
        second = ((F*q-3*d*d)*z[0]+L*alpha-d*w*z[1])/(w*y)
        if direct is not None:
            # Evolve coordinate displacement T, rather than integrated clock time.
            u = (t-entry)/(exit_field-entry)
            hp = 3*(4*u*(1-u))**2*4*(1-2*u)/(exit_field-entry)
            return [first,second,-alpha/y-direct*hp*z[2]/(1+direct*h)]
        return [first,second,-alpha/y,-h*alpha/y]
    y,w,D,d,C,q,F,L,tau = point(entry)
    init = [1.,tau*L/(w*(1+tau*D)),0.]
    if direct is None:
        init.append(0.)
    out = solve_ivp(rhs,(entry,exit_field),init,method=method,rtol=2e-12,
                    atol=1e-20,max_step=5e-4)
    assert out.success
    z = out.y[:,-1]
    y,w,D,d,C,q,F,L,tau = point(exit_field)
    bare = tau*L*z[0]-w*(1+tau*D)*z[1]
    f = 3*y*flow(exit_field,sample(exit_field)[0],seed)[0]-q
    return np.r_[bare+f*z[2],f*z[3:]]


if __name__=='__main__':
    for a,c,base,kinetic,field in [(300,600000,.409807566,.433156,.455998),
                                   (0,2000000,.350791103,.366931,.382334)]:
        print('model',a,c,flush=True)
        def zero(lam):
            def target(r):
                R,S = response(a,c,r)
                return R+lam*S
            return brentq(target,base-.002,base+.003,xtol=1e-12)
        baseline, changed = zero(0.),zero(1.)
        assert abs(baseline-base)<1e-8 and baseline<changed<kinetic
        print('baseline %.11f doubled %.11f shift %.7g'%(baseline,changed,changed-baseline),flush=True)
        # Choose a zero above the kinetic reference with endpoint units fixed.
        target = kinetic+.001
        R,S = response(a,c,target)
        lam = -R/S
        assert lam>0 and target<field
        print('target %.9f R %.10g slope %.10g lambda %.10g'%(target,R,S,lam),flush=True)
        for m in ('DOP853','Radau'):
            for coupling,r in [(1.,changed),(lam,target)]:
                h = .0001
                vals = np.array([response(a,c,z,m,direct=coupling)[0] for z in (r-h,r,r+h)])
                print(m,'lambda %.8g'%coupling,' '.join('%.7g'%z for z in vals),flush=True)
                assert vals[0]*vals[2]<0 and abs(vals[1])<1e-16
