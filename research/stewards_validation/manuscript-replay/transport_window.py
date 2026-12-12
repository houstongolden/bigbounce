"""Windowed curvature pairs after projecting out the free tensor subspace."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre


def evaluate(initial,early,end,method,rhs,read,gains,params,flow,start,factor):
    half = .004
    sol = solve_ivp(flow,(early,end+half),start,method=method,dense_output=True,
                    rtol=2e-11,atol=2e-15)
    assert sol.success
    def sample(t):
        x = sol.sol(t)
        F,_,q,u,y = params(t)[4:]
        pair = np.stack([x,flow(t,x)*y/(3*np.sqrt(F*q))])
        out = 9*pair[:,6:10]
        out[:,:2] -= 4*(pair[:,:2]*x[4])
        out[1,:2] -= 4*x[:2]*pair[1,4]
        return out,y
    def coeff(angle):
        return gains(early,initial(angle,'kinetic','kinetic'))[0]
    root = np.arctan2(-coeff(0.),coeff(np.pi/2))%np.pi
    F,_,q,u,_ = params(early)[4:]
    scale = np.sqrt(F*q)/u
    origin = np.arctan2(-.46656965309535636/scale,.8192279148168076)
    labels = [('root',root),('locked',1.5491208500882307-origin)]
    cases = []
    for name,theta in labels:
        for lower in ('kinetic','expansion'):
            a,b = [initial(theta,lower,rule) for rule in ('kinetic','expansion')]
            a[18:] = b[18:] = 0.
            np.testing.assert_array_equal(a[:17],b[:17])
            cases.append((name,lower,a,b,(a[17]-b[17])*a[:2]))
    def full(data):
        check = solve_ivp(rhs,(early,end+half),data,method=method,dense_output=True,
                          rtol=2e-10,atol=2e-19)
        assert check.success
        return check.sol
    direct = [full(x) for x in cases[0][2:4]] if factor==1 else None
    at = sample(early)[0]
    incoming = np.linalg.solve(at[:,2:],at[:,:2])
    for width in (.00025,.001,.004):
        for n in (12,24,64,128):
            panels = n//16 if n>=64 else 1
            local,weights = roots_legendre(n//panels)
            nodes = ((local[None,:]+1+2*np.arange(panels)[:,None])/panels-1).ravel()
            w = np.tile(weights,panels)/panels
            t = end+width*nodes
            obs,y = zip(*(sample(s) for s in t),strict=True)
            weights = w/np.array(y)
            M = (np.sqrt(weights/weights.sum())[:,None,None]*np.array(obs)).reshape(-1,4)
            T,H = M[:,:2],M[:,2:]
            Q,_ = np.linalg.qr(H,mode='reduced')
            E = T-Q@(Q.T@T)
            # Equal input norm in (A, v/omega) at unit scalar momentum.
            _,sv,vt = np.linalg.svd(E@np.diag([1.,scale]),full_matrices=False)
            weak = np.arctan2(vt[1,1],vt[1,0])%np.pi
            test = np.array([np.cos(weak),scale*np.sin(weak)])
            np.testing.assert_allclose(np.linalg.norm(E@test),sv[1],rtol=1e-7,atol=1e-14)
            if direct and n==128:
                contrast = np.stack([read(s,direct[0](s))[2:]-read(s,direct[1](s))[2:] for s in t])
                error = np.max(abs(contrast-np.array(obs)[:,:,:2]@cases[0][-1]))
                print('direct',method,width,error,flush=True)
                assert error<1e-11
            for label,lower,a,b,v in cases:
                actual = T@v
                fitted = np.linalg.lstsq(H,actual,rcond=None)[0]
                np.testing.assert_allclose(actual-H@fitted,E@v,rtol=1e-8,atol=1e-17)
                norm = np.linalg.norm
                print('pair',method,factor,width,n,label,lower,norm(actual),norm(H@incoming@v),
                      norm(E@v),*sv,np.linalg.cond(H),norm(actual[::2]),norm(actual[1::2]),
                      norm(v/[1.,scale]),weak,flush=True)
