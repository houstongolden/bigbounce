"""Predict the first shear-odd correction from an isotropic background."""
from math import sqrt, exp
import json
from signed_background import branch, matter, flow, entry, exit_field, solve_ivp, brentq

if not __debug__:
    raise RuntimeError("Run with assertions")


def trajectory(seed, end=exit_field):
    left, right = [branch(seed,t,'DOP853') for t in (entry, end)]
    hi,_,vi,ai = left(entry)
    def sample(t):
        state = (left if t < 0 else right)(t)
        h,y,v,a = state
        w = abs(hi)*exp(vi-v)
        s = seed*exp(-v)
        X = y*y/2
        b = .003*y**3
        C = X*(1-matter(t)[0]+30*X)+3*h*b+.75*b*b
        Q = hi**2*exp(2*(ai-a))
        return state,y,w,h-s-b/2,3*s,C,Q
    return sample


def run(model, kinetic, sample, seed, eps, prediction=None, end_phi=exit_field):
    a2,a3 = (300,600000) if model=='mixed' else (0,2000000)
    def params(t):
        state,y,w,D,delta,C,Q = sample(t)
        X = y*y/2
        F = 1+a2*X**2+a3*X**3
        G = 1-3*a2*X**2-5*a3*X**3
        return y,w,D,delta,C,Q,F,G
    def endpoint(t,x):
        y,w,D,_,C,Q,_,G = params(t)
        tau = .0045*y**3/C
        if kinetic:
            Hprime,yprime = flow(t,sample(t)[0],seed)[:2]
            tau -= (3*Hprime*y-Q*x)/(yprime*C)
        return w,tau/(w*(1+tau*D)),G*Q
    def integrate(rhs,start):
        sol = solve_ivp(rhs,(entry,end_phi),start,method='DOP853',rtol=3e-12,atol=1e-21,max_step=5e-4)
        assert sol.success
        return sol.y[:,-1]

    if prediction is None:
        wi,si,gi = endpoint(entry,0)
        wo,so,go = endpoint(end_phi,0)
        def leading(t,v):
            y,w,_,_,_,Q,F,_ = params(t)
            return [w/y,F*Q/(w*y)]
        I,J = integrate(leading,[0,0])
        B = J+si*gi-so*go
        a = (27*I+9*(so*wo**2-si*wi**2))/B
        def odd(t,v):
            i,h,_ = v
            y,w,_,_,_,Q,F,_ = params(t)
            return [w/y,(F*Q*a/w-27*w)/y,(-4*i*F*Q*a/w-6*w*h)/y]
        init = 9*wi**2+gi*a
        end = 9*wo**2+go*a
        _,h,res = integrate(odd,[0,si*init,si**2*wi**2*init])
        assert abs(h-so*end)<1e-14
        b = -(res-so**2*wo**2*end+4*I*so*go*a)/B
        return a,b

    def residual(scaled):
        x = scaled*eps
        def boundary(t):
            w,S,GQ = endpoint(t,x)
            return S*(params(t)[3]**2+GQ*x)/eps
        def rate(t,z):
            y,w,D,d,C,Q,F,G = params(t)
            h = z[0]*eps
            return [(F*Q*x-3*d*d-2*d*w*h-(D*w*h-d*d-G*Q*x)**2/C)/(w*y*eps)]
        return integrate(rate,[boundary(entry)])[0]-boundary(end_phi)
    limits = (.8*prediction,1.2*prediction) if end_phi==exit_field else (.15**2/eps,.75**2/eps)
    return sqrt(brentq(residual,*limits,xtol=1e-13)*eps)


def fraction(seed):
    H,_,v,_ = branch(seed,entry,'DOP853')(entry)
    s = seed*exp(-v)
    return s*s/(H*H-s*s)


if __name__ == '__main__':
    iso = trajectory(0.)
    cases = [(model,k) for model in ('mixed','x3') for k in (False,True)]
    predicted = {key:run(*key,iso,0.,0.) for key in cases}
    for eps in (1e-2,1e-3,1e-4):
        s = brentq(lambda u:fraction(u)-eps,0,1.e-5,xtol=1.e-23)
        samples = [(trajectory(u),u) for u in (s,-s)]
        for key in cases:
            a,b = predicted[key]
            rp,rn = [run(*key,tr,u,eps,a) for tr,u in samples]
            ratio = (rp-rn)*sqrt(a)/(b*eps)
            print(json.dumps(dict(model=key[0],kinetic=key[1],eps=eps,a=a,b=b,
                                  positive=rp,negative=rn,observed_over_leading=ratio)),flush=True)
